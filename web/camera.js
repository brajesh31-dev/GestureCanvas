// No camera, model download, or third-party script executes at import time.
export class CameraSession {
  constructor(video,onSample,onStatus){
    this.video=video;this.onSample=onSample;this.onStatus=onStatus;this.generation=0;this.stream=null;this.detector=null;this.raf=0;
  }
  stop(){
    this.generation++;
    cancelAnimationFrame(this.raf);this.raf=0;
    this.stream?.getTracks().forEach(t=>t.stop());this.stream=null;
    this.video.pause();this.video.srcObject=null;
    try{this.detector?.close();}catch{/* Release camera even if detector cleanup fails. */}finally{this.detector=null;}
    this.onSample(null);
  }
  async start(file){
    this.stop();const generation=this.generation;
    const alive=()=>generation===this.generation;
    let detector=null,stream=null;
    if(!navigator.mediaDevices?.getUserMedia)throw Error("Use HTTPS or localhost with a supported browser.");
    if(file.size<=0||file.size>50*1024*1024)throw Error("Model must be a nonempty file of at most 50 MB.");
    this.onStatus("Loading local tracking runtime...");
    try{
      const {FilesetResolver,HandLandmarker}=await import("./vendor/vision_bundle.mjs");
      const files=await FilesetResolver.forVisionTasks(new URL("./vendor/wasm/",import.meta.url).href);
      if(!alive())return false;
      detector=await HandLandmarker.createFromOptions(files,{baseOptions:{modelAssetBuffer:new Uint8Array(await file.arrayBuffer())},runningMode:"VIDEO",numHands:1,minHandDetectionConfidence:.5,minHandPresenceConfidence:.5,minTrackingConfidence:.5});
      if(!alive())return false;
      this.onStatus("Waiting for camera permission...");
      stream=await navigator.mediaDevices.getUserMedia({video:{width:{ideal:640},height:{ideal:480},facingMode:"user"},audio:false});
      if(!alive())return false;
      this.stream=stream;stream=null;this.detector=detector;detector=null;
      this.video.srcObject=this.stream;await this.video.play();
      if(!alive())return false;
      let lastVideo=-1,lastTime=-1,since=null,raw=false;
      const loop=now=>{
        if(!alive())return;
        try{
          if(this.video.readyState>=2 && this.video.currentTime!==lastVideo){
            if(lastTime>=0&&now-lastTime>200){since=null;raw=false;this.onSample(null);}
            lastTime=now;lastVideo=this.video.currentTime;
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
          this.raf=requestAnimationFrame(loop);
        }catch(error){this.stop();this.onStatus("Tracking stopped: "+error.message);}
      };
      this.onStatus("Camera active · local one-hand tracking");
      this.raf=requestAnimationFrame(loop);return true;
    }catch(error){if(alive())this.stop();else return false;throw error;}
    finally{stream?.getTracks().forEach(t=>t.stop());detector?.close();}
  }
}
