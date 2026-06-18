"""
Shared agent core. Builds the STT -> LLM -> TTS pipeline so that BOTH the free
local mic test and the phone-call server use the exact same brain and voice.
"""

import os

from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.audio.vad.vad_analyzer import VADParams
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.task import PipelineParams, PipelineTask
from pipecat.processors.aggregators.openai_llm_context import OpenAILLMContext
from pipecat.services.azure.tts import AzureTTSService
from pipecat.services.groq.llm import GroqLLMService
from pipecat.services.groq.stt import GroqSTTService

from prompts import GREETING, SYSTEM_PROMPT


def make_vad():
    """Faster turn-taking: respond after 0.5s of silence (default is 0.8s).
    Lower = snappier replies, but too low can cut the caller off mid-sentence."""
    return SileroVADAnalyzer(params=VADParams(stop_secs=0.5))


def build_services():
    """Create the three AI services (cheap stack)."""
    # Speech to text. Default: Groq Whisper (fast, free tier is generous — only
    # the LLM hit limits, not STT). Set STT_PROVIDER=openai to use OpenAI Whisper
    # instead (no Groq dependency at all — uses your OpenAI key/credit).
    stt_provider = os.getenv("STT_PROVIDER", "groq").lower()
    if stt_provider == "openai" and os.getenv("OPENAI_API_KEY"):
        from pipecat.services.openai.stt import OpenAISTTService

        stt = OpenAISTTService(
            api_key=os.getenv("OPENAI_API_KEY"),
            model=os.getenv("OPENAI_STT_MODEL", "whisper-1"),
            language="ur",
        )
    else:
        stt = GroqSTTService(
            api_key=os.getenv("GROQ_API_KEY"),
            model="whisper-large-v3-turbo",
            language="ur",
        )

    # Brain: prefer OpenAI (GPT) if a key is set — more reliable + better
    # engagement, no Groq free daily limit. Otherwise fall back to Groq Llama.
    if os.getenv("OPENAI_API_KEY"):
        from pipecat.services.openai.llm import OpenAILLMService

        llm = OpenAILLMService(
            api_key=os.getenv("OPENAI_API_KEY"),
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        )
    else:
        llm = GroqLLMService(
            api_key=os.getenv("GROQ_API_KEY"),
            model=os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
        )

    # Voice (TTS): if an ElevenLabs key is set, use it (far more realistic).
    # Otherwise fall back to Azure Uzma (free but robotic).
    if os.getenv("ELEVENLABS_API_KEY"):
        from pipecat.services.elevenlabs.tts import ElevenLabsTTSService

        # multilingual_v2 supports Urdu and auto-detects language from text
        # (flash/turbo v2.5 reject language_code 'ur'). No language param needed.
        tts = ElevenLabsTTSService(
            api_key=os.getenv("ELEVENLABS_API_KEY"),
            # Cloned native Pakistani female voice (set in .env).
            voice_id=os.getenv("ELEVENLABS_VOICE_ID", "XrExE9yKIg1WjnnlVkGX"),
            model=os.getenv("ELEVENLABS_MODEL", "eleven_multilingual_v2"),
            params=ElevenLabsTTSService.InputParams(
                stability=0.45,        # thori lower = zyada expressive/natural
                similarity_boost=0.9,  # higher = cloned awaaz ke zyada qareeb
                style=0.15,            # halka style, distortion se bachne ke liye
                use_speaker_boost=True,
            ),
        )
    else:
        tts = AzureTTSService(
            api_key=os.getenv("AZURE_SPEECH_KEY"),
            region=os.getenv("AZURE_SPEECH_REGION"),
            voice="ur-PK-UzmaNeural",
        )
    return stt, llm, tts


def build_task(transport) -> tuple[PipelineTask, "OpenAILLMContext", object, object]:
    """
    Wire the full pipeline around a given transport (local audio OR phone).
    Returns (task, context_aggregator, tts) so the caller can trigger the
    opening greeting on connect.
    """
    stt, llm, tts = build_services()

    context = OpenAILLMContext(
        messages=[{"role": "system", "content": SYSTEM_PROMPT}],
    )
    context_aggregator = llm.create_context_aggregator(context)

    pipeline = Pipeline(
        [
            transport.input(),
            stt,
            context_aggregator.user(),
            llm,
            tts,
            transport.output(),
            context_aggregator.assistant(),
        ]
    )

    task = PipelineTask(
        pipeline,
        params=PipelineParams(allow_interruptions=True),
    )
    return task, context_aggregator, tts


async def queue_greeting(task):
    """Agent speaks first, like a real outbound call. Queue a TTSSpeakFrame on the
    task (the recommended way) so it's spoken only AFTER the pipeline's StartFrame
    has initialized every processor - avoids a race where TTS isn't ready yet."""
    from pipecat.frames.frames import TTSSpeakFrame

    await task.queue_frame(TTSSpeakFrame(GREETING))
