from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, List
import io
import edge_tts
import base64

from app.config import get_settings
from app.auth import get_current_user
from app import models

router = APIRouter(prefix="/tts", tags=["tts"])

class TTSRequest(BaseModel):
    text: str
    voice: Optional[str] = None
    rate: Optional[str] = None

class TTSVoice(BaseModel):
    name: str
    display_name: str
    locale: str
    gender: str

VOICES = [
    TTSVoice(name="zh-CN-XiaoxiaoNeural", display_name="晓晓", locale="zh-CN", gender="Female"),
    TTSVoice(name="zh-CN-XiaoyiNeural", display_name="晓伊", locale="zh-CN", gender="Female"),
    TTSVoice(name="zh-CN-YunjianNeural", display_name="云健", locale="zh-CN", gender="Male"),
    TTSVoice(name="zh-CN-YunxiNeural", display_name="云希", locale="zh-CN", gender="Male"),
    TTSVoice(name="zh-CN-YunxiaNeural", display_name="云夏", locale="zh-CN", gender="Male"),
    TTSVoice(name="zh-CN-YunyangNeural", display_name="云扬", locale="zh-CN", gender="Male"),
    TTSVoice(name="en-US-AriaNeural", display_name="Aria", locale="en-US", gender="Female"),
    TTSVoice(name="en-US-GuyNeural", display_name="Guy", locale="en-US", gender="Male"),
]

@router.get("/voices", response_model=List[TTSVoice])
def get_voices():
    """获取可用语音列表"""
    return VOICES

@router.post("/speak")
async def text_to_speech(
    req: TTSRequest,
    current_user: models.User = Depends(get_current_user)
):
    """文本转语音"""
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text is empty")
    
    settings = get_settings()
    voice = req.voice or settings.TTS_DEFAULT_VOICE
    rate = req.rate or settings.TTS_DEFAULT_RATE
    
    # 限制文本长度
    text = req.text[:5000]  # 最多 5000 字符
    
    communicate = edge_tts.Communicate(text, voice, rate=rate)
    
    # 收集音频数据
    audio_buffer = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_buffer.write(chunk["data"])
    
    audio_buffer.seek(0)
    
    return StreamingResponse(
        audio_buffer,
        media_type="audio/mp3",
        headers={
            "Content-Disposition": "attachment; filename=speech.mp3",
            "X-Text-Length": str(len(text)),
        }
    )

@router.post("/generate")
async def generate_audio(
    req: TTSRequest,
    current_user: models.User = Depends(get_current_user)
):
    """生成音频文件（返回 base64 或 URL）"""
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text is empty")
    
    settings = get_settings()
    voice = req.voice or settings.TTS_DEFAULT_VOICE
    rate = req.rate or settings.TTS_DEFAULT_RATE
    
    text = req.text[:5000]
    
    communicate = edge_tts.Communicate(text, voice, rate=rate)
    
    audio_buffer = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_buffer.write(chunk["data"])
    
    audio_buffer.seek(0)
    audio_data = audio_buffer.read()
    audio_base64 = base64.b64encode(audio_data).decode("utf-8")
    
    return {
        "code": 200,
        "data": {
            "audio_base64": audio_base64,
            "format": "mp3",
            "duration_estimate": len(text) * 0.3,  # 粗略估计
        }
    }
