import sherpa_onnx, wave, numpy as np, sys
M='/tmp/claude-0/-home-claude/1d913633-b6c6-58c9-a6e1-f5b89ce31c29/scratchpad/asr/sherpa-onnx-whisper-small/'
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=M+'small-encoder.int8.onnx',decoder=M+'small-decoder.int8.onnx',tokens=M+'small-tokens.txt',language='fr',task='transcribe')
for p in sys.argv[1:]:
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    sr=w.getframerate(); a=np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a)
    s=r.create_stream(); s.accept_waveform(16000,a); r.decode_stream(s); print(p, s.result.text)
