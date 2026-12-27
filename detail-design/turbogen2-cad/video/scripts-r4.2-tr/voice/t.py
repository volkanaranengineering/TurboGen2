import wave,sys
from piper import PiperVoice,SynthesisConfig
V={}
def say(v,text,out,ls=1.0,**k):
    d=f'/home/user/tts/vits-piper-tr_TR-{v}-medium/tr_TR-{v}-medium.onnx'
    V[v]=V.get(v) or PiperVoice.load(d)
    with wave.open(out,'wb') as w: V[v].synthesize_wav(text,w,syn_config=SynthesisConfig(length_scale=ls,**k))
if __name__=='__main__':
    T='Bu, TG iki yüz. İnsansız hava araçları için elektrik üreten küçük bir gaz türbini. Hava, alternatörün çevresindeki halka kanaldan girer ve çark tarafından sıkıştırılır.'
    for v in('dfki','fahrettin','fettah'): say(v,T,v+'.wav')
