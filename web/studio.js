import { CameraSession } from "./camera.js";

const $ = id => document.getElementById(id);
const canvas = $("art"), ctx = canvas.getContext("2d");
const colors = {white:"#ffffff",black:"#000000",teal:"#2dd4bf",blue:"#3b82f6",rose:"#f43f5e",yellow:"#facc15",purple:"#a855f7"};
let color = "teal", size = 8, erase = false, mode = "pointer";
let strokes = [], redo = [], active = null, owner = null, simulated = false;
let keyboard = {x:.5,y:.5}, pointerId = null;
const MAX_STROKES = 200, MAX_POINTS = 2048;
function status(message){ $("status").textContent = message; }
function coords(p){ return [p.x * canvas.width, p.y * canvas.height]; }
function style(s){
  ctx.globalCompositeOperation = s.erase ? "destination-out" : "source-over";
  ctx.strokeStyle = ctx.fillStyle = s.color;
  ctx.lineWidth = s.size; ctx.lineJoin = ctx.lineCap = "round";
}
function dot(s,p){style(s);ctx.beginPath();ctx.arc(...coords(p),s.size/2,0,Math.PI*2);ctx.fill();}
function segment(s,a,b){style(s);ctx.beginPath();ctx.moveTo(...coords(a));ctx.lineTo(...coords(b));ctx.stroke();}
function render(){
  ctx.globalCompositeOperation="source-over";ctx.clearRect(0,0,canvas.width,canvas.height);
  for(const s of [...strokes,...(active?[active]:[])]){
    dot(s,s.points[0]);for(let i=1;i<s.points.length;i++)segment(s,s.points[i-1],s.points[i]);
  }
}
function sync(){
  const count=strokes.length+(active?1:0);
  $("count").textContent = count+" strokes";
  $("undo").disabled = !strokes.length && !active;
  $("redo").disabled = !redo.length;
}
function end(){if(active){strokes.push(active);active=null;sync();}owner=null;}
function releaseInput(){end();simulated=false;$("pinch").setAttribute("aria-pressed","false");const id=pointerId;pointerId=null;if(id!==null&&canvas.hasPointerCapture(id))canvas.releasePointerCapture(id);}
function begin(p,source){
  if(active || strokes.length>=MAX_STROKES){if(strokes.length>=MAX_STROKES)status("Canvas full. Undo or clear.");return false;}
  active={color:colors[color],size,erase,points:[p]};owner=source;redo=[];dot(active,p);sync();return true;
}
function append(p,source){
  if(!active || owner!==source)return;
  const prev=active.points.at(-1);
  if(prev.x===p.x && prev.y===p.y)return;
  if(active.points.length>=MAX_POINTS){end();status("Stroke limit reached. Release input.");return;}
  active.points.push(p);segment(active,prev,p);
}
function position(e){
  const r=canvas.getBoundingClientRect();
  return {x:Math.max(0,Math.min(1,(e.clientX-r.left)/r.width)),y:Math.max(0,Math.min(1,(e.clientY-r.top)/r.height))};
}
function cursor(p){
  if(!p){$("cursor").hidden=true;return;}
  $("cursor").hidden=false;
  $("cursor").style.left=(p.x*100)+"%";$("cursor").style.top=(p.y*100)+"%";
}
function setMode(next){
  releaseInput();cameraArmed=false;mode=next;cursor(null);
  for(const name of ["pointer","simulate"])$(name).setAttribute("aria-pressed",String(mode===name));
  $("pinch").disabled=mode!=="simulate";
  $("mode-label").textContent={pointer:"Pointer mode",simulate:"Simulation mode",camera:"Camera mode"}[mode];
  status(mode==="simulate"?"Toggle simulated pinch, then move over the canvas.":mode==="camera"?"Release pinch before drawing.":"Pointer or keyboard ready.");
}
canvas.addEventListener("pointerdown",e=>{
  if(mode!=="pointer" || !$("confirm").hidden || pointerId!==null || e.button!==0)return;
  e.preventDefault();canvas.focus();releaseInput();pointerId=e.pointerId;canvas.setPointerCapture(e.pointerId);
  begin(position(e),"pointer");
});
canvas.addEventListener("pointermove",e=>{
  const p=position(e);
  if(mode==="pointer" && e.pointerId===pointerId)append(p,"pointer");
  if(mode==="simulate" && $("confirm").hidden){cursor(p);if(simulated){if(!active){if(!begin(p,"simulation"))releaseInput();}else{append(p,"simulation");if(!active)releaseInput();}}}
});
function pointerEnd(e){if(e.pointerId===pointerId){end();pointerId=null;}}
for(const name of ["pointerup","pointercancel","lostpointercapture"])canvas.addEventListener(name,pointerEnd);
canvas.addEventListener("pointerleave",()=>{if(mode==="simulate"){releaseInput();cursor(null);status("Simulation released.");}});
canvas.addEventListener("keydown",e=>{
  if(mode!=="pointer" || !$("confirm").hidden)return;
  if(e.key==="Escape"){e.preventDefault();releaseInput();status("Drawing ended.");return;}
  const delta=e.shiftKey ? .05 : .015;
  const moves={ArrowLeft:[-delta,0],ArrowRight:[delta,0],ArrowUp:[0,-delta],ArrowDown:[0,delta]};
  if(e.key in moves){e.preventDefault();const [dx,dy]=moves[e.key];keyboard={x:Math.max(0,Math.min(1,keyboard.x+dx)),y:Math.max(0,Math.min(1,keyboard.y+dy))};cursor(keyboard);append(keyboard,"keyboard");}
  else if(e.code==="Space"){e.preventDefault();if(e.repeat)return;if(owner==="keyboard"){end();status("Keyboard stroke ended.");}else{releaseInput();if(begin(keyboard,"keyboard")){cursor(keyboard);status("Keyboard drawing active.");}}}
});
canvas.addEventListener("blur",()=>{if(owner==="keyboard"){end();status("Keyboard stroke ended.");}});
$("pinch").onclick=()=>{if(mode!=="simulate" || !$("confirm").hidden)return;if(simulated){releaseInput();status("Simulated pinch released.");}else{simulated=true;$("pinch").setAttribute("aria-pressed","true");status("Simulated pinch active. Move over the canvas.");}};
function updateBrush(){releaseInput();cameraArmed=false;$("erase").setAttribute("aria-pressed",String(erase));$("size-value").textContent=size+" px";for(const b of $("palette").children)b.setAttribute("aria-pressed",String(!erase&&b.dataset.color===color));}
for(const name of Object.keys(colors)){
  const b=document.createElement("button");b.type="button";b.dataset.color=name;b.setAttribute("aria-label",name+" brush");b.title=name;b.onclick=()=>{color=name;erase=false;updateBrush();status(name+" brush selected.");};$("palette").append(b);
}
$("size").oninput=()=>{size=Number($("size").value);updateBrush();};
$("erase").onclick=()=>{erase=!erase;updateBrush();status(erase?"Eraser selected.":"Brush selected.");};
$("undo").onclick=()=>{releaseInput();cameraArmed=false;if(strokes.length){redo.push(strokes.pop());render();sync();status("Undid stroke.");if($("undo").disabled)$("redo").focus();}};
$("redo").onclick=()=>{releaseInput();cameraArmed=false;if(redo.length){strokes.push(redo.pop());render();sync();status("Restored stroke.");if($("redo").disabled)$("undo").focus();}};
$("clear").onclick=()=>{releaseInput();cameraArmed=false; $("confirm").hidden=false;status("Clear artwork? Confirm or cancel.");$("no-clear").focus();};
$("no-clear").onclick=()=>{ $("confirm").hidden=true;$("clear").focus();status("Clear cancelled.");};
$("confirm").addEventListener("keydown",e=>{if(e.key==="Escape"){e.preventDefault();$("no-clear").click();}});
$("yes-clear").onclick=()=>{releaseInput();strokes=[];redo=[];render();sync();$("confirm").hidden=true;$("clear").focus();status("Artwork and history cleared.");};
$("export").onclick=()=>{releaseInput();cameraArmed=false;canvas.toBlob(blob=>{if(!blob){status("PNG export failed.");return;}const url=URL.createObjectURL(blob);const a=document.createElement("a");a.href=url;a.download="gesturecanvas-"+Date.now()+".png";a.click();setTimeout(()=>URL.revokeObjectURL(url),3000);status("Artwork-only PNG exported.");},"image/png");};
let cameraArmed=false;
const session = new CameraSession($("video"),(sample)=>{
  if(mode!=="camera" || !$("confirm").hidden)return;
  if(!sample){end();cameraArmed=false;cursor(null);return;}
  cursor(sample.point);
  if(!sample.rawPinch){end();cameraArmed=true;return;}
  if(!sample.pinching){end();return;}
  if(!cameraArmed)return;
  if(!active){if(!begin(sample.point,"camera"))cameraArmed=false;}
  else {append(sample.point,"camera");if(!active)cameraArmed=false;}
},message=>{$("camera-state").textContent=message;if(message.startsWith("Tracking stopped:"))stopCamera();});
function stopCamera(){session.stop();$("video").hidden=true;$("start").disabled=false;$("stop").disabled=true;if(mode==="camera")setMode("pointer");}
$("pointer").onclick=()=>{stopCamera();$("camera-state").textContent="Camera off";setMode("pointer");};
$("simulate").onclick=()=>{stopCamera();$("camera-state").textContent="Camera off";setMode("simulate");};
$("start").onclick=async()=>{
  const file=$("model").files[0];if(!file){$("camera-state").textContent="Choose a local model file first.";return;}
  releaseInput();$("start").disabled=true;$("stop").disabled=false;
  try{
    if(await session.start(file)){setMode("camera");$("video").hidden=false;if(document.activeElement===document.body||document.activeElement===$("start"))$("stop").focus();}
  }catch(error){$("camera-state").textContent="Camera unavailable: "+error.message;stopCamera();}
};
$("stop").onclick=()=>{stopCamera();$("camera-state").textContent="Camera off";$("start").focus();};
window.addEventListener("pagehide",()=>{stopCamera();$("camera-state").textContent="Camera off";releaseInput();});
document.addEventListener("visibilitychange",()=>{if(document.hidden){stopCamera();$("camera-state").textContent="Camera off";releaseInput();cursor(null);}});
updateBrush();sync();
