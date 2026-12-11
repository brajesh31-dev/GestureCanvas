import {CameraSession} from "../web/camera.js";

function assert(value,message){if(!value)throw Error(message);}
function deferred(){let resolve,reject;const promise=new Promise((a,b)=>{resolve=a;reject=b;});return {promise,resolve,reject};}
function fixture(){
  const events=[], samples=[], frames=new Map();
  let id=0, stopped=0, closed=0, requested=0, loaded=0;
  const track=new EventTarget();
  track.readyState="live";
  track.stop=()=>{stopped++;track.readyState="ended";};
  const stream={getTracks:()=>[track]};
  const video={srcObject:null,readyState:2,currentTime:0,videoWidth:640,videoHeight:480,
    play:async()=>{},pause:()=>{}};
  const landmarks=Array.from({length:21},()=>({x:.4,y:.4}));
  landmarks[0]={x:.4,y:.7};landmarks[9]={x:.4,y:.4};
  landmarks[4]={x:.4,y:.4};landmarks[8]={x:.42,y:.4};
  const detector={detectForVideo:()=>({landmarks:[landmarks]}),close:()=>{closed++;}};
  const devices={getUserMedia:async(options)=>{requested++;assert(options.audio===false,"audio requested");return stream;}};
  const runtime={FilesetResolver:{forVisionTasks:async()=>({})},HandLandmarker:{createFromOptions:async()=>detector}};
  const session=new CameraSession(video,s=>samples.push(s),s=>events.push(s),{
    loadRuntime:async()=>{loaded++;return runtime;},mediaDevices:()=>devices,
    requestFrame:fn=>{frames.set(++id,fn);return id;},cancelFrame:n=>frames.delete(n)
  });
  const file={size:1,arrayBuffer:async()=>new Uint8Array([1]).buffer};
  const tick=(now,time)=>{video.currentTime=time;const entry=frames.entries().next().value;assert(entry,"no scheduled frame");frames.delete(entry[0]);entry[1](now);};
  return {session,file,video,track,stream,detector,devices,runtime,samples,events,frames,tick,
    counts:()=>({stopped,closed,requested,loaded})};
}
async function rejects(p){try{await p;}catch{return;}throw Error("Expected rejection");}
export async function checkCamera(){
  const passed=[];
  {
    const f=fixture();
    assert(f.counts().loaded===0&&f.counts().requested===0,"startup side effects");
    await rejects(f.session.start({...f.file,size:0}));
    assert(f.counts().loaded===0&&f.counts().requested===0,"invalid model invoked dependency");
    passed.push("no implicit access / invalid model");
  }
  {
    const f=fixture();
    assert(await f.session.start(f.file),"start failed");
    f.tick(0,0);f.tick(100,1);
    assert(f.samples.at(-1).pinching,"pinch debounce failed");
    f.tick(301,1);
    assert(f.samples.at(-1)===null,"stalled frame did not disarm");
    f.tick(320,2);
    assert(!f.samples.at(-1).pinching,"stale pinch resumed");
    f.session.stop();f.session.stop();
    assert(f.counts().stopped===1&&f.counts().closed===1&&!f.frames.size&&!f.video.srcObject,"stop not idempotent");
    passed.push("start / debounce / stall / stop");
  }
  {
    const f=fixture();f.devices.getUserMedia=async()=>{throw Error("permission denied");};
    await rejects(f.session.start(f.file));
    assert(f.counts().closed===1&&!f.frames.size&&!f.video.srcObject,"denied permission leaked detector");
    passed.push("permission denial");
  }
  {
    const f=fixture();const gate=deferred(),entered=deferred();
    f.devices.getUserMedia=()=>{entered.resolve();return gate.promise;};
    const starting=f.session.start(f.file);await entered.promise;f.session.stop();gate.resolve(f.stream);
    assert(await starting===false,"cancelled start succeeded");
    assert(f.counts().stopped===1&&f.counts().closed===1&&!f.frames.size,"late permission leaked");
    passed.push("stop during permission request");
  }
  {
    const f=fixture();const gate=deferred(),entered=deferred();
    f.runtime.HandLandmarker.createFromOptions=()=>{entered.resolve();return gate.promise;};
    const starting=f.session.start(f.file);await entered.promise;f.session.stop();gate.resolve(f.detector);
    assert(await starting===false&&f.counts().closed===1&&f.counts().requested===0,"late model leaked");
    passed.push("stop during detector creation");
  }
  {
    const f=fixture();await f.session.start(f.file);
    f.track.dispatchEvent(new Event("ended"));
    assert(f.counts().closed===1&&f.counts().stopped===1&&!f.frames.size&&f.events.at(-1).includes("disconnected"),"ended track leaked");
    passed.push("device disconnect");
  }
  {
    const f=fixture();await f.session.start(f.file);
    f.detector.detectForVideo=()=>{throw Error("mock inference failure");};
    f.tick(1,0);
    assert(f.counts().closed===1&&f.counts().stopped===1&&!f.frames.size&&f.events.at(-1).includes("mock inference failure"),"inference failure leaked");
    passed.push("inference failure");
  }
  {
    const f=fixture();f.video.play=async()=>{throw Error("play rejected");};
    await rejects(f.session.start(f.file));
    assert(f.counts().stopped===1&&f.counts().closed===1&&!f.video.srcObject&&!f.frames.size,"play rejection leaked");
    passed.push("video playback rejection");
  }
  return passed;
}
