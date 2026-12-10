const {apiBase}=require('../../config')
const languages=require('../../i18n')
const clamp=v=>Math.max(0,Math.min(1,v))
Page({
  data:{lang:'zh',t:languages.zh,advanced:false,lama:false,face:false,upscale:false,stageKeys:[],warningKeys:[],engineKey:'',source:'',result:'',cw:300,ch:300,brush:24,enhance:false,ai:true,engineLabel:'',busy:false,hasStrokes:false,showOriginal:false},
  strokes:[], current:null,
  onLoad(){const lang=wx.getStorageSync('restore_language')==='en'?'en':'zh';this.setLanguage(lang);},
  setLanguage(lang){const t=languages[lang];this.setData({lang,t,engineLabel:this.data.stageKeys.map(k=>t[k]||k).join(' → '),warningText:this.data.warningKeys.map(k=>t[k]||k).join(' · ')});wx.setNavigationBarTitle({title:t.nav});wx.setStorageSync('restore_language',lang);},
  switchLanguage(){this.setLanguage(this.data.lang==='zh'?'en':'zh');},
  toggleLama(e){this.setData({lama:e.detail.value});},
  toggleFace(e){this.setData({face:e.detail.value});},
  toggleUpscale(e){this.setData({upscale:e.detail.value});},
  toggleAdvanced(e){this.setData({advanced:e.detail.value});},
  detect(){if(this.data.busy||!this.img||!this.data.source)return;this.setData({busy:true});this.current=null;wx.uploadFile({url:apiBase+'/detect',filePath:this.data.source,name:'image',timeout:60000,success:r=>{try{const d=JSON.parse(r.data);if(r.statusCode!==200||!Array.isArray(d.strokes))throw Error();const remaining=Math.max(0,120-this.strokes.length);const s=d.strokes.slice(0,remaining);this.strokes.push(...s);this.setData({hasStrokes:!!this.strokes.length});this.draw();this.toast(s.length?this.data.t.detected:this.data.t.none);}catch(e){this.toast(this.data.t.failed);}},fail:()=>this.toast(this.data.t.failed),complete:()=>this.setData({busy:false})});},
  choosePhoto(){
    if(this.data.busy)return;
    wx.chooseMedia({count:1,mediaType:['image'],sourceType:['album','camera'],sizeType:['original'],success:({tempFiles})=>{
      const f=tempFiles[0]; if(f.size>8*1024*1024){this.toast(this.data.t.tooLarge);return;}
      wx.getImageInfo({src:f.tempFilePath,success:info=>{
        const maxW=wx.getSystemInfoSync().windowWidth-64*wx.getSystemInfoSync().windowWidth/750-48*wx.getSystemInfoSync().windowWidth/750;
        const s=Math.min(maxW/info.width,460/info.height);
        this.strokes=[];this.current=null;this.ctx=null;this.img=null;
        this.setData({source:f.tempFilePath,result:'',showOriginal:false,hasStrokes:false,cw:Math.max(1,Math.floor(info.width*s)),ch:Math.max(1,Math.floor(info.height*s))},()=>this.initCanvas());
      },fail:()=>this.toast(this.data.t.readError)});
    }});
  },
  initCanvas(){
    this.createSelectorQuery().select('#editor').fields({node:true,size:true,rect:true}).exec(res=>{
      const r=res[0];if(!r||!r.node){this.toast(this.data.t.canvasError);return;}
      const dpr=wx.getSystemInfoSync().pixelRatio||1; const c=r.node;
      c.width=Math.round(r.width*dpr);c.height=Math.round(r.height*dpr);
      this.canvas=c;this.rect=r;this.ctx=c.getContext('2d');this.ctx.scale(c.width/r.width,c.height/r.height);
      const img=c.createImage();img.onload=()=>{this.img=img;this.draw();};img.onerror=()=>this.toast(this.data.t.imageError);img.src=this.data.source;
    });
  },
  point(e){const t=e.touches&&e.touches[0];if(!t)return null;const r=this.rect;
    const x=Number.isFinite(t.x)?t.x:t.clientX-r.left;
    const y=Number.isFinite(t.y)?t.y:t.clientY-r.top;
    if(!Number.isFinite(x)||!Number.isFinite(y))return null;
    return [clamp(x/r.width),clamp(y/r.height)];
  },
  start(e){if(this.data.busy||!this.img||!this.rect)return;const p=this.point(e);if(!p)return;
    if(this.strokes.length>=120){this.toast(this.data.t.strokeLimit);return;}
    this.current={width:this.data.brush/this.rect.width,points:[p]};this.strokes.push(this.current);this.setData({hasStrokes:true});this.draw();},
  move(e){if(!this.current||this.data.busy)return;const p=this.point(e);if(!p)return;const a=this.current.points; if(a.length>=1500)return; const q=a[a.length-1];if(Math.hypot((p[0]-q[0])*this.rect.width,(p[1]-q[1])*this.rect.height)<1.5)return;a.push(p);this.draw();},
  end(){this.current=null;},
  draw(){if(!this.ctx||!this.img)return;const c=this.ctx,w=this.rect.width,h=this.rect.height;c.clearRect(0,0,w,h);c.drawImage(this.img,0,0,w,h);
    c.lineCap='round';c.lineJoin='round';c.strokeStyle='rgba(255,61,66,0.58)';c.fillStyle=c.strokeStyle;
    for(const s of this.strokes){const a=s.points;if(s.kind==='box'){c.fillRect(a[0][0]*w,a[0][1]*h,(a[1][0]-a[0][0])*w,(a[1][1]-a[0][1])*h);continue;}const r=s.width*w/2;c.lineWidth=r*2;c.beginPath();if(a.length===1){c.arc(a[0][0]*w,a[0][1]*h,r,0,2*Math.PI);c.fill();}else{c.moveTo(a[0][0]*w,a[0][1]*h);for(const p of a.slice(1))c.lineTo(p[0]*w,p[1]*h);c.stroke();}}},
  brushChange(e){this.setData({brush:e.detail.value});},toggleAI(e){this.setData({ai:e.detail.value});},toggleEnhance(e){this.setData({enhance:e.detail.value});},
  undo(){if(this.data.busy)return;this.current=null;this.strokes.pop();this.setData({hasStrokes:!!this.strokes.length});this.draw();},
  clear(){if(this.data.busy)return;this.current=null;this.strokes=[];this.setData({hasStrokes:false});this.draw();},
  repair(){if(this.data.busy||!this.img||(!this.strokes.length&&!this.data.enhance&&!this.data.face&&!this.data.upscale))return;
    this.current=null;this.setData({busy:true});
    wx.uploadFile({url:apiBase+'/repair',filePath:this.data.source,name:'image',timeout:180000,formData:{strokes:JSON.stringify(this.strokes),enhance:String(this.data.enhance),engine:this.data.lama?'lama':this.data.advanced?'advanced':this.data.ai?'auto':'classic',face_restore:String(this.data.face),upscale:this.data.upscale?'2':'1'},
      success:r=>{try{const d=JSON.parse(r.data);if(r.statusCode!==200||!d.image)throw Error(this.data.lang==='zh'&&typeof d.detail==='string'?d.detail:this.data.t.repairError);const path=wx.env.USER_DATA_PATH+'/repair_'+Date.now()+'.jpg';wx.getFileSystemManager().writeFile({filePath:path,data:d.image,encoding:'base64',success:()=>{this.removeOldResult();this.lastResult=path;this.img=null;this.ctx=null;this.setData({result:path,showOriginal:false,engineKey:d.engine,stageKeys:d.stages||[d.engine],warningKeys:d.warnings||[],engineLabel:(d.stages||[d.engine]).map(k=>this.data.t[k]||k).join(' → '),warningText:(d.warnings||[]).map(k=>this.data.t[k]||k).join(' · ')});},fail:()=>this.toast(this.data.t.tempError),complete:()=>this.setData({busy:false})});}catch(e){this.toast(e.message||this.data.t.repairError);this.setData({busy:false});}},
      fail:()=>{this.toast(this.data.t.failed);this.setData({busy:false});}});
  },
  removeOldResult(){if(this.lastResult){wx.getFileSystemManager().unlink({filePath:this.lastResult,fail:()=>{}});this.lastResult=null;}},
  again(){this.setData({result:'',showOriginal:false},()=>this.initCanvas());},
  compare(){this.setData({showOriginal:!this.data.showOriginal});},
  preview(){const p=this.data.showOriginal?this.data.source:this.data.result;wx.previewImage({urls:[p]});},
  save(){if(!this.data.result)return;wx.saveImageToPhotosAlbum({filePath:this.data.result,success:()=>this.toast(this.data.t.saved),fail:()=>wx.showModal({title:this.data.t.saveError,content:this.data.t.saveHint,confirmText:this.data.t.settings,success:r=>{if(r.confirm)wx.openSetting({});}})});},
  onUnload(){this.removeOldResult();},toast(title){wx.showToast({title:String(title).slice(0,60),icon:'none'});}
});
