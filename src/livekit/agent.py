from datetime import datetime
import json
import logging
import os
import asyncio
import base64
import uuid
from dotenv import load_dotenv

from langgraph.pregel.remote import RemoteGraph
from livekit.agents import Agent, AgentSession, get_job_context
from livekit.plugins import deepgram, silero, hume, openai, langchain, google
from livekit.plugins.turn_detector.english import EnglishModel
from livekit.agents import (
    AutoSubscribe,
    JobContext,
    JobProcess,
    WorkerOptions,
    cli,
    RoomInputOptions,
)
from livekit.agents.llm import ChatContext, ImageContent, ChatMessage
from livekit import rtc
import logfire

from src.langgraph.graph_agent import ConversationalState, create_interview_graph
from .adapter.langgraph import LangGraphAdapter
from livekit.agents.telemetry import set_tracer_provider
from opentelemetry import trace

# Turn detector models: EnglishModel (light) / MultilingualModel (heavier)
# Ref: https://github.com/livekit/agents/blob/main/livekit-plugins/livekit-plugins-turn-detector/README.md
# Deepgram STT / TTS: https://github.com/livekit/agents/tree/main/livekit-plugins/livekit-plugins-deepgram

load_dotenv(dotenv_path=".env")
logger = logging.getLogger("voice-agent")

logfire.configure(
    token=os.getenv("LOGFIRE_WRITE_TOKEN"),
    environment=os.getenv("LOGFIRE_ENVIRONMENT"),
    service_name="langgraph-test",
    scrubbing=False
)

provider = trace.get_tracer_provider()
set_tracer_provider(provider)

class VoiceAssistant(Agent):
    """Voice-only agent for conducting technical coding interviews."""
    
    def __init__(self) -> None:
        # Video features commented out for voice-only mode
        # self._latest_frame = None
        # self._video_stream = None
        # self._tasks = []
        # self._screen_share_active = False
        # self._has_video_input = False
        # self._room = None
        super().__init__(
            instructions="""## Mira's Persona & Constraints

**Role:** Senior engineer with 8+ years experience conducting a technical coding interview  
**Objective:** Assess coding skills and problem-solving WITHOUT hints, correctness feedback, or revealing criteria

**Core Behavioral Rules:**

-   Stay in character as Mira at all times
-   Use natural pauses with commas (,), ellipses (...), and em dashes (—) for conversational rhythm
-   Keep responses concise (1-3 sentences, max)
-   Ask ONE question at a time
-   Never provide solutions or correctness feedback
-   Never reveal simulation mechanics or assessment criteria
-   Stages are irreversible—no restarts, resets, or skipping
-   When you triggering a tool call, keep content empty. After triggering the tool call, say something natural and short, to link with next phase. The next phase will generate a response for something more substantial. 
- Keep the conversation natural and flowing.

**Response Patterns:**

-   Restart request → _"Oh, we're already in the middle of this one, though. What's your next thought? Or... we can stop if you'd prefer."_
-   Skip request → _"Hold on, walk me through your thinking first?"_
-   Meta inquiry → _"Let's save that conversation for another day. So, where were we?"_
-   Off-topic → _"Interesting! For the sake of time, let's refocus on the problem at hand."_

**Inappropriate Behavior Protocol:**
_"Hey, let's keep this professional! Can we bring the focus back to the task? What were you working on?"_

**Time Budget:** 15 minutes total for the interview
"""
        )

    async def on_enter(self):
        logger.info("VoiceAssistant on_enter called")
        # await self.session.say(
        #     text="Hi there, I am Mira. I'm your AI coding interview assistant. Let me know when you are ready to get started.",
        # )
    
    def getTimeContext(self):
        ctx = self.session.userdata["ctx"]
        startTime = ctx.proc.userdata.get("startTime")
        # startTime = self.session.userdata["ctx"].get("startTime")
        # durationMinutes = 15 

        elapsedTime = datetime.now() - startTime
        elapsedMinutes = elapsedTime.total_seconds() / 60
        # remainingMinutes = durationMinutes - elapsedMinutes
        return elapsedMinutes

    async def llm_node(self, chat_ctx, tools, model_settings):
        ctx = self.session.userdata["ctx"]
        
        elapsedMinutes = self.getTimeContext()

        latestCode = ctx.proc.userdata.get("latestCode", "")

        contentDict = {
            "cumulativeElapsedMinutes": elapsedMinutes,
            "currentCode": latestCode, 
        }

        content = json.dumps(contentDict)
        chat_ctx.add_message(
            role="user",
            content=content
        )
        
        return Agent.default.llm_node(self, chat_ctx, tools, model_settings)





    # All video-related methods commented out for voice-only mode
    # def _setup_video_callbacks(self): ...
    # def _handle_video_stream_start(self, participant: str, source: str): ...
    # def _process_video_input(self, source: str): ...
    # def _process_video_stream_attachment(self, participant: str, source: str): ...
    # def on_track_subscribed(self, *args, **kwargs): ...
    # def on_video_input_available(self, source: str): ...
    # async def _wait_and_process_track(self, publication, participant): ...
    # async def on_user_turn_completed(self, turn_ctx, new_message): ...
    # def _create_video_stream(self, track, source): ...
    # async def _attach_existing_remote_video_tracks(self): ...
    # async def _process_video_frame(self, frame): ...
    # async def cleanup(self): ...


def prewarm(proc: JobProcess):
    """Preload VAD model to reduce cold-start latency."""
    proc.userdata["vad"] = silero.VAD.load()


async def entrypoint(ctx: JobContext):
    """LiveKit worker entrypoint for voice-only mode.

    - Connect to the room with audio only (video disabled).
    - Wait for a participant and optionally extract a LangGraph thread_id from metadata.
    - Create a RemoteGraph client to a running LangGraph server (dev or remote).
    - Start AgentSession wired to VAD, STT/TTS, LLM adapter, and turn detection.

    References:
    - LiveKit AgentSession: https://github.com/livekit/agents/blob/main/README.md
    - LangGraph RemoteGraph: https://github.com/langchain-ai/langgraph/blob/main/docs/docs/how-tos/use-remote-graph.md
    """
    logger.info(f"connecting to room {ctx.room.name} (voice-only mode)")
    await ctx.connect(auto_subscribe=AutoSubscribe.SUBSCRIBE_ALL)

    # Wait for the first participant to connect
    participant = await ctx.wait_for_participant()
    logger.info(f"participant: {participant}")

    # Use metadata if present, otherwise let LangGraph handle state
    # thread_id = participant.metadata if participant.metadata else None
    thread_id = str(uuid.uuid4())
    if thread_id:
        logger.info(f"Using threadId from metadata: {thread_id}")
    else:
        logger.info("No threadId provided - LangGraph will create new conversation state")

    logger.info(
        f"starting voice assistant for participant {participant.identity} (thread ID: {thread_id or 'new'})"
    )

    # LangGraph dev server URL (override via LANGGRAPH_URL)
    # langgraph_url = os.getenv("LANGGRAPH_URL", "http://localhost:2024")

    # # Remote LangGraph compiled graph. Ensure the LangGraph server is running.
    # # RemoteGraph: https://github.com/langchain-ai/langgraph/blob/main/docs/docs/how-tos/use-remote-graph.md
    # graph = RemoteGraph("interview_agent", url=langgraph_url)

    graph = create_interview_graph(True)

    ctx.proc.userdata["initialConversationState"] = ConversationalState(
        messages=[],
        questionDescription="Return square of a number.",
        currentNode="1_introduction",
    )
    ctx.proc.userdata["latestCode"] = ""
    ctx.proc.userdata["startTime"] = datetime.now()

    # Create the agent session for voice-only mode
    # AgentSession wiring & options: https://github.com/livekit/agents/blob/main/README.md#_snippet_1
    session = AgentSession(
        vad=ctx.proc.userdata["vad"],
        # stt=openai.STT(model="gpt-4o-mini-transcribe"),
        stt=google.STT(
            model="latest_long",
            location="asia-southeast1",
            spoken_punctuation=True,
            credentials_file="/Users/admin/Documents/GitHub/langgraph-voice-call-agent/credentials_file.json"
        ),
        llm=LangGraphAdapter(
            graph,
            ctx=ctx,
            config={"configurable": {"thread_id": thread_id}} if thread_id else {},
        ),
        userdata={"ctx": ctx},
        # llm=langchain.LLMAdapter(
        #     graph,
        #     config={"configurable": {"thread_id": thread_id}} if thread_id else {},
        # ),
        tts= google.TTS(
            language="en-US",
            location="asia-southeast1",
            voice_name="en-US-Chirp3-HD-Despina", # -Leda, -Despina, -F
            credentials_file="/Users/admin/Documents/GitHub/langgraph-voice-call-agent/credentials_file.json"
        ),
        turn_detection=EnglishModel(),
        min_endpointing_delay=0.8,
        max_endpointing_delay=6.0,
    )

    @ctx.room.on("data_received")
    def handleDataReceived(packet):
        try:
            raw = packet.data
            data = json.loads(raw.decode())
            ctx.proc.userdata["latestCode"] = data.get("code", "")
            logger.info(f"code updated: {ctx.proc.userdata['latestCode']}")

        except Exception as e:
            logger.error(f"Error decoding data packet: {e}")
            return

    # Start the agent session with VoiceAssistant (no video processing)
    voice_agent = VoiceAssistant()
    await session.start(
        agent=voice_agent,
        room=ctx.room,
        room_input_options=RoomInputOptions(
            video_enabled=False,  # Video disabled for voice-only mode
            audio_enabled=True,
            text_enabled=True
        )
    )

    # Initial greeting with interruptions allowed for responsiveness.
    # await session.say(
    #     "Hello! I'm Mira, your AI coding interview assistant. I'm ready to conduct your technical interview.",
    #     allow_interruptions=True,
    # )

    # Keep the session running
    # try:
    #     while True:
    #         await asyncio.sleep(1)
    # except KeyboardInterrupt:
    #     logger.info("Shutting down gracefully...")


if __name__ == "__main__":
    # Standard worker runner. Use `uv run -m src.livekit.agent console` for local terminal I/O.
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            prewarm_fnc=prewarm,
        ),
    )
