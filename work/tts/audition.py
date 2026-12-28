# same two lines in several free local voices, to compare. nobody has listened yet: measured only
import sys,os,time,soundfile as sf,numpy as np
L=[('a',"Long before the town, there was the river. This is Bay Miwok land."),('b',"The blast took seconds. What killed some of them came after. Miners have a word for it.")]
D=dict(q1="An older American man in his late sixties with a low, weathered, slightly hoarse voice. He speaks slowly and quietly, close to the microphone, tired and matter-of-fact, with long pauses between sentences. Documentary narration, no drama, no announcer tone.",
q2="An older American woman in her sixties with a low, warm, worn voice. She speaks slowly and quietly, close to the microphone, tired and plain, with long pauses between sentences. Intimate documentary narration, no drama.",
q3="A middle-aged American man with a deep, soft, gravelly voice, speaking almost under his breath, very close to the microphone. Slow, restrained, sad but steady. Film narration, natural and unpolished.",
q4="A woman in her forties with a low, dry, calm American voice from Northern California. Quiet, intimate, unhurried, a little tired, natural breaths. Film narration, not an advert.")
if __name__=='__main__':
    os.makedirs('tts/aud',exist_ok=True)
    from mlx_audio.tts.utils import load_model
    import mlx.core as mx
    m=load_model('mlx-community/Qwen3-TTS-12Hz-1.7B-VoiceDesign-bf16')
    for k in sys.argv[1:] or D:
        for n,t in L:
            f=f'tts/aud/{k}_{n}.wav'
            if os.path.exists(f): continue
            mx.random.seed(7); t0=time.time(); r=list(m.generate_voice_design(text=t,language='English',instruct=D[k])); a=np.concatenate([np.array(x.audio) for x in r]); sf.write(f,a,r[0].sample_rate); print(k,n,round(len(a)/r[0].sample_rate,2),'s audio in',round(time.time()-t0,1),flush=True)
