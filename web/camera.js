// No camera, model download, or third-party script executes at import time.
export class CameraSession {
  constructor(video,onSample,onStatus,dependencies={}){
    this.loadRuntime=dependencies.loadRuntime??(()=>import('./vendor/vision_bundle.mjs'));
    this.mediaDevices=dependencies.mediaDevices??(()=>navigator.mediaDevices);
    this.requestFrame=dependencies.requestFrame??(fn=>requestAnimationFrame(fn));
    this.cancelFrame=dependencies.cancelFrame??(id=>cancelAnimationFrame(id));
    this.video=video;this.onSample=onSample;this.onStatus=onStatus;this.generation=0;this.stream=null;this.detector=null;this.raf=0;
  }
  stop(){
    this.generation++;
    this.cancelFrame(this.raf);this.raf=0;
    const stream=this.stream;this.stream=null;
    stream?.getTracks().forEach(t=>t.stop());
    this.video.pause();this.video.srcObject=null;
    try{this.detector?.close();}catch{/* Release camera even if detector cleanup fails. */}finally{this.detector=null;}
    this.onSample(null);
  }
  async start(file){
    this.stop();const generation=this.generation;
    const alive=()=>generation===this.generation;
    let detector=null,stream=null;
    const devices=this.mediaDevices();
    if(!devices?.getUserMedia)throw Error("Use HTTPS or localhost with a supported browser.");
    if(file.size<=0||file.size>50*1024*1024)throw Error("Model must be a nonempty file of at most 50 MB.");
    this.onStatus("Loading local tracking runtime...");
    try{
      const {FilesetResolver,HandLandmarker}=await this.loadRuntime();
      const files=await FilesetResolver.forVisionTasks(new URL("./vendor/wasm/",import.meta.url).href);
      if(!alive())return false;
      const buffer=new Uint8Array(await file.arrayBuffer());
      if(!alive())return false;
      detector=await HandLandmarker.createFromOptions(files,{baseOptions:{modelAssetBuffer:buffer},runningMode:"VIDEO",numHands:1,minHandDetectionConfidence:.5,minHandPresenceConfidence:.5,minTrackingConfidence:.5});
      if(!alive())return false;
      this.onStatus("Waiting for camera permission...");
      stream=await devices.getUserMedia({video:{width:{ideal:640},height:{ideal:480},facingMode:"user"},audio:false});
      if(!alive())return false;
      this.stream=stream;stream=null;this.detector=detector;detector=null;
      for(const track of this.stream.getTracks()){
        track.addEventListener('ended',()=>{if(alive()){this.stop();this.onStatus('Tracking stopped: camera disconnected.');}},{once:true});
        if(track.readyState==='ended'){this.stop();this.onStatus('Tracking stopped: camera disconnected.');return false;}
      }
      this.video.srcObject=this.stream;await this.video.play();
      if(!alive())return false;
      let lastVideo=-1,lastTime=-1,since=null,raw=false,stalled=false;
      const loop=now=>{
        if(!alive())return;
        try{
          if(lastTime>=0&&now-lastTime>200&&!stalled){since=null;raw=false;stalled=true;this.onSample(null);}
          if(this.video.readyState>=2 && this.video.currentTime!==lastVideo){
            if(lastTime>=0&&now-lastTime>200){since=null;raw=false;this.onSample(null);}
            stalled=false;lastTime=now;lastVideo=this.video.currentTime;
            const result=this.detector.detectForVideo(this.video,now),p=result.landmarks?.[0];
            if(p?.length!==21){since=null;raw=false;this.onSample(null);}
            else{
              const aspect=this.video.videoWidth/this.video.videoHeight;
              const distance=(a,b)=>Math.hypot((p[a].x-p[b].x)*aspect,p[a].y-p[b].y);
              const scale=distance(0,9),ratio=distance(4,8)/scale;
              const point={x:1-p[8].x,y:p[8].y};
              if(!Number.isFinite(ratio)||scale<1e-9||![point.x,point.y].every(v=>Number.isFinite(v)&&v>=0&&v<=1)){
                raw=false;since=null;this.onSample(null);
              }else{
                raw = ratio <= (raw ? .40 : .28);
                if(!raw)since=null;else if(since===null)since=now;
                this.onSample({point,rawPinch:raw,pinching:raw&&now-since>=90});
              }
            }
          }
          this.raf=this.requestFrame(loop);
        }catch(error){this.stop();this.onStatus("Tracking stopped: "+error.message);}
      };
      this.onStatus("Camera active · local one-hand tracking");
      this.raf=this.requestFrame(loop);return true;
    }catch(error){if(alive())this.stop();else return false;throw error;}
    finally{stream?.getTracks().forEach(t=>t.stop());try{detector?.close();}catch{/* A cancelled startup must not reject because cleanup failed. */}}
  }
}
