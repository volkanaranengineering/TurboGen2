import sherpa_onnx,soundfile as sf
d='/home/user/sup/sherpa-onnx-supertonic-3-tts-int8-2026-05-11/'
T=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(supertonic=sherpa_onnx.OfflineTtsSupertonicModelConfig(duration_predictor=d+'duration_predictor.int8.onnx',text_encoder=d+'text_encoder.int8.onnx',vector_estimator=d+'vector_estimator.int8.onnx',vocoder=d+'vocoder.int8.onnx',tts_json=d+'tts.json',unicode_indexer=d+'unicode_indexer.bin',voice_style=d+'voice.bin'),num_threads=2,provider='cpu')))
def say(sid,text,out,speed=1.0,steps=16):
    g=sherpa_onnx.GenerationConfig();g.sid=sid;g.num_steps=steps;g.speed=speed;g.extra['lang']='tr'
    a=T.generate(text,g);sf.write(out,a.samples,a.sample_rate,subtype='PCM_16');return a.sample_rate
