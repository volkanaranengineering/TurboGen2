import sherpa_onnx,soundfile as sf,sys,numpy as np
d='/home/user/tts/sherpa-onnx-whisper-small/small-'
R=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',language='tr',num_threads=4)
def hear(f):
    a,r=sf.read(f,dtype='float32'); a=a if a.ndim==1 else a.mean(1); a=np.concatenate([a,np.zeros(r//2,'float32')]); s=R.create_stream();s.accept_waveform(r,a);R.decode_stream(s);return s.result.text
if __name__=='__main__':
    for f in sys.argv[1:]: print(f,hear(f))
