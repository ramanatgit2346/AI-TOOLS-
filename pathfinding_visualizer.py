from IPython.display import display, HTML

html = r"""
<style>
  #pf-app * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Courier New', monospace; }
  #pf-app { background: #0f1117; color: #e2e8f0; padding: 16px; border-radius: 10px; user-select: none; }
  #pf-title { font-size: 15px; font-weight: bold; letter-spacing: .05em; color: #a5b4fc; margin-bottom: 12px; }
  .pf-row { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-bottom: 8px; }
  .pf-lbl { font-size: 11px; color: #94a3b8; margin-right: 2px; }
  .pf-sep { width: 1px; height: 22px; background: #2d3250; }
  .pf-btn { padding: 5px 14px; font-size: 12px; font-family: 'Courier New', monospace; background: #1e2130; color: #e2e8f0; border: 1px solid #2d3250; border-radius: 6px; cursor: pointer; transition: background .12s; }
  .pf-btn:hover { background: #2d3250; }
  .pf-btn.active { background: #1e3a5f; border-color: #3b82f6; color: #93c5fd; }
  .pf-btn.run    { background: #166534; border-color: #22c55e; color: #86efac; }
  .pf-btn.run:hover { background: #15803d; }
  .pf-btn.soft   { border-color: #6366f1; color: #a5b4fc; }
  .pf-btn.danger { background: #7f1d1d; border-color: #ef4444; color: #fca5a5; }
  .pf-btn:disabled { opacity: .4; cursor: default; pointer-events: none; }
  #pf-canvas { display: block; border: 1px solid #1e2130; border-radius: 6px; cursor: crosshair; touch-action: none; }
  #pf-stats { display: flex; gap: 24px; margin-top: 10px; }
  .ps-lbl { font-size: 10px; color: #64748b; }
  .ps-val { font-size: 20px; font-weight: bold; color: #e2e8f0; }
  #pf-legend { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 8px; }
  .pl { display: flex; align-items: center; gap: 5px; font-size: 11px; color: #94a3b8; }
  .pl-dot { width: 12px; height: 12px; border-radius: 3px; flex-shrink: 0; }
  #pf-msg { font-size: 11px; color: #64748b; margin-top: 6px; min-height: 16px; }
  input[type=range] { accent-color: #6366f1; width: 90px; vertical-align: middle; }
</style>
<div id="pf-app">
  <div id="pf-title">⬡ Pathfinding Visualizer &nbsp;<span style="font-size:11px;font-weight:normal;color:#475569">BFS · DFS · A*</span></div>
  <div class="pf-row">
    <span class="pf-lbl">Algorithm</span>
    <button class="pf-btn active" id="btn-BFS" onclick="PF.setAlgo('BFS')">BFS</button>
    <button class="pf-btn"        id="btn-DFS" onclick="PF.setAlgo('DFS')">DFS</button>
    <button class="pf-btn"        id="btn-AS"  onclick="PF.setAlgo('A*')">A*</button>
    <div class="pf-sep"></div>
    <button class="pf-btn run"    id="pf-run"   onclick="PF.run()">▶ Visualize</button>
    <button class="pf-btn soft"   id="pf-reset" onclick="PF.resetPath()">↺ Reset path</button>
    <button class="pf-btn danger" id="pf-clear" onclick="PF.clearAll()">⊗ Clear all</button>
  </div>
  <div class="pf-row">
    <span class="pf-lbl">Draw</span>
    <button class="pf-btn active" id="mode-wall"  onclick="PF.setMode('wall')">⬛ Wall</button>
    <button class="pf-btn"        id="mode-start" onclick="PF.setMode('start')">🟢 Start</button>
    <button class="pf-btn"        id="mode-end"   onclick="PF.setMode('end')">🔴 End</button>
    <div class="pf-sep"></div>
    <span class="pf-lbl">Speed</span>
    <input type="range" id="pf-speed" min="1" max="5" value="3" oninput="document.getElementById('pf-spv').textContent=this.value">
    <span id="pf-spv" style="font-size:12px;color:#94a3b8;min-width:12px">3</span>
  </div>
  <canvas id="pf-canvas"></canvas>
  <div id="pf-stats">
    <div><div class="ps-lbl">Visited</div>    <div class="ps-val" id="pf-sv">–</div></div>
    <div><div class="ps-lbl">Path length</div><div class="ps-val" id="pf-sp">–</div></div>
    <div><div class="ps-lbl">Algorithm</div>  <div class="ps-val" id="pf-sa" style="font-size:14px;padding-top:5px">–</div></div>
  </div>
  <div id="pf-legend">
    <div class="pl"><div class="pl-dot" style="background:#22c55e"></div>Start</div>
    <div class="pl"><div class="pl-dot" style="background:#ef4444"></div>End</div>
    <div class="pl"><div class="pl-dot" style="background:#2d3250"></div>Wall</div>
    <div class="pl"><div class="pl-dot" style="background:#3b82f6"></div>Visited</div>
    <div class="pl"><div class="pl-dot" style="background:#fbbf24"></div>Path</div>
  </div>
  <div id="pf-msg">Click or drag to draw walls · Right-click to erase</div>
</div>
<script>
(function(){
  const COLS=52,ROWS=26,CELL=17;
  const cv=document.getElementById('pf-canvas');
  cv.width=COLS*CELL; cv.height=ROWS*CELL;
  const ctx=cv.getContext('2d');
  let grid,SR=4,SC=4,ER=ROWS-5,EC=COLS-5;
  let algo='BFS',mode='wall',running=false,painting=false,ptype=null;
  const CLR={bg:'#0f1117',gl:'#191f2e',wall:'#2d3250',vis:'#1e3a5f',visBd:'#3b82f6',path:'#78350f',pathBd:'#fbbf24',start:'#22c55e',end:'#ef4444'};
  function initGrid(){ grid=Array.from({length:ROWS},()=>new Uint8Array(COLS)); }
  function draw(){
    ctx.fillStyle=CLR.bg; ctx.fillRect(0,0,cv.width,cv.height);
    for(let r=0;r<ROWS;r++) for(let c=0;c<COLS;c++){
      const x=c*CELL,y=r*CELL,v=grid[r][c];
      if(r===SR&&c===SC){dot(x,y,CLR.start);continue;}
      if(r===ER&&c===EC){dot(x,y,CLR.end);continue;}
      if(v===1){ctx.fillStyle=CLR.wall;ctx.fillRect(x+1,y+1,CELL-2,CELL-2);}
      else if(v===2){ctx.fillStyle=CLR.vis;ctx.fillRect(x+1,y+1,CELL-2,CELL-2);ctx.strokeStyle=CLR.visBd;ctx.lineWidth=.8;ctx.strokeRect(x+1.5,y+1.5,CELL-3,CELL-3);}
      else if(v===3){ctx.fillStyle=CLR.path;ctx.fillRect(x+1,y+1,CELL-2,CELL-2);ctx.strokeStyle=CLR.pathBd;ctx.lineWidth=1;ctx.strokeRect(x+1.5,y+1.5,CELL-3,CELL-3);}
      else{ctx.strokeStyle=CLR.gl;ctx.lineWidth=.5;ctx.strokeRect(x+.5,y+.5,CELL-1,CELL-1);}
    }
  }
  function dot(x,y,color){const cx=x+CELL/2,cy=y+CELL/2,r=CELL*.37;ctx.beginPath();ctx.arc(cx,cy,r,0,Math.PI*2);ctx.fillStyle=color;ctx.fill();}
  function bfs(){
    const vis=Array.from({length:ROWS},()=>new Uint8Array(COLS));
    const prev=Array.from({length:ROWS},()=>Array(COLS).fill(null));
    const q=[[SR,SC]],ord=[];vis[SR][SC]=1;
    const D=[[-1,0],[1,0],[0,-1],[0,1]];
    while(q.length){const[r,c]=q.shift();ord.push([r,c]);if(r===ER&&c===EC)break;for(const[dr,dc]of D){const nr=r+dr,nc=c+dc;if(nr>=0&&nr<ROWS&&nc>=0&&nc<COLS&&!vis[nr][nc]&&grid[nr][nc]!==1){vis[nr][nc]=1;prev[nr][nc]=[r,c];q.push([nr,nc]);}}}
    return{ord,prev};
  }
  function dfs(){
    const vis=Array.from({length:ROWS},()=>new Uint8Array(COLS));
    const prev=Array.from({length:ROWS},()=>Array(COLS).fill(null));
    const stk=[[SR,SC]],ord=[];vis[SR][SC]=1;
    const D=[[-1,0],[1,0],[0,-1],[0,1]];
    while(stk.length){const[r,c]=stk.pop();ord.push([r,c]);if(r===ER&&c===EC)break;for(const[dr,dc]of D){const nr=r+dr,nc=c+dc;if(nr>=0&&nr<ROWS&&nc>=0&&nc<COLS&&!vis[nr][nc]&&grid[nr][nc]!==1){vis[nr][nc]=1;prev[nr][nc]=[r,c];stk.push([nr,nc]);}}}
    return{ord,prev};
  }
  function astar(){
    const h=(r,c)=>Math.abs(r-ER)+Math.abs(c-EC);
    const g=Array.from({length:ROWS},()=>new Float32Array(COLS).fill(1e9));
    const prev=Array.from({length:ROWS},()=>Array(COLS).fill(null));
    const cl=Array.from({length:ROWS},()=>new Uint8Array(COLS));
    g[SR][SC]=0;const heap=[[h(SR,SC),SR,SC]],ord=[];
    const D=[[-1,0],[1,0],[0,-1],[0,1]];
    function pop(){let mi=0;for(let i=1;i<heap.length;i++)if(heap[i][0]<heap[mi][0])mi=i;return heap.splice(mi,1)[0];}
    while(heap.length){const[,r,c]=pop();if(cl[r][c])continue;cl[r][c]=1;ord.push([r,c]);if(r===ER&&c===EC)break;for(const[dr,dc]of D){const nr=r+dr,nc=c+dc;if(nr>=0&&nr<ROWS&&nc>=0&&nc<COLS&&!cl[nr][nc]&&grid[nr][nc]!==1){const ng=g[r][c]+1;if(ng<g[nr][nc]){g[nr][nc]=ng;prev[nr][nc]=[r,c];heap.push([ng+h(nr,nc),nr,nc]);}}}}
    return{ord,prev};
  }
  function getPath(prev){if(!prev[ER][EC]&&!(ER===SR&&EC===SC))return[];const p=[];let cur=[ER,EC];while(cur&&!(cur[0]===SR&&cur[1]===SC)){p.push(cur);cur=prev[cur[0]][cur[1]];}return p.reverse();}
  function delay(){return[60,22,8,3,1][+document.getElementById('pf-speed').value-1];}
  function sleep(ms){return new Promise(r=>setTimeout(r,ms));}
  function msg(t){document.getElementById('pf-msg').textContent=t;}
  function setLock(on){['pf-run','pf-reset','pf-clear'].forEach(id=>{document.getElementById(id).disabled=on;});document.getElementById('pf-run').textContent=on?'⏳ Running…':'▶ Visualize';}
  async function runViz(){
    if(running)return;
    resetPath();running=true;setLock(true);
    document.getElementById('pf-sa').textContent=algo;msg(`Running ${algo}…`);
    const{ord,prev}=algo==='BFS'?bfs():algo==='DFS'?dfs():astar();
    const d=delay();
    for(let i=0;i<ord.length;i++){const[r,c]=ord[i];if((r===SR&&c===SC)||(r===ER&&c===EC))continue;grid[r][c]=2;if(i%3===0||d>6){draw();await sleep(d);}}
    document.getElementById('pf-sv').textContent=ord.length;draw();await sleep(20);
    const path=getPath(prev);
    if(path.length){for(const[r,c]of path){if((r===SR&&c===SC)||(r===ER&&c===EC))continue;grid[r][c]=3;draw();await sleep(Math.max(d,22));}document.getElementById('pf-sp').textContent=path.length+1;msg(`${algo} done · Visited: ${ord.length} · Path: ${path.length+1} cells`);}
    else{document.getElementById('pf-sp').textContent='No path';msg('No path found — clear some walls and try again.');}
    draw();running=false;setLock(false);
  }
  function resetPath(){if(running)return;for(let r=0;r<ROWS;r++)for(let c=0;c<COLS;c++)if(grid[r][c]>1)grid[r][c]=0;['pf-sv','pf-sp','pf-sa'].forEach(id=>{document.getElementById(id).textContent='–';});msg('Click or drag to draw walls · Right-click to erase');draw();}
  function clearAll(){if(running)return;initGrid();resetPath();}
  function cellAt(e){const rc=cv.getBoundingClientRect();const sx=cv.width/rc.width,sy=cv.height/rc.height;const px=(e.clientX||(e.touches&&e.touches[0]?e.touches[0].clientX:0))-rc.left;const py=(e.clientY||(e.touches&&e.touches[0]?e.touches[0].clientY:0))-rc.top;const c=Math.floor(px*sx/CELL),r=Math.floor(py*sy/CELL);return(r>=0&&r<ROWS&&c>=0&&c<COLS)?[r,c]:null;}
  function applyCell(r,c,erase){if(mode==='start'){SR=r;SC=c;draw();return;}if(mode==='end'){ER=r;EC=c;draw();return;}if((r===SR&&c===SC)||(r===ER&&c===EC))return;if(erase||ptype==='erase'){grid[r][c]=0;}else{if(ptype===null)ptype=grid[r][c]===1?'erase':'wall';grid[r][c]=ptype==='wall'?1:0;}draw();}
  cv.addEventListener('mousedown',e=>{if(running)return;e.preventDefault();const cell=cellAt(e);if(!cell)return;painting=true;ptype=e.button===2?'erase':null;applyCell(...cell,e.button===2);});
  cv.addEventListener('mousemove',e=>{if(!painting||running)return;const cell=cellAt(e);if(cell)applyCell(...cell,ptype==='erase');});
  cv.addEventListener('mouseup',()=>{painting=false;ptype=null;});
  cv.addEventListener('mouseleave',()=>{painting=false;ptype=null;});
  cv.addEventListener('contextmenu',e=>e.preventDefault());
  cv.addEventListener('touchstart',e=>{if(running)return;e.preventDefault();const cell=cellAt(e);if(!cell)return;painting=true;ptype='wall';applyCell(...cell,false);},{passive:false});
  cv.addEventListener('touchmove',e=>{if(!painting)return;e.preventDefault();const cell=cellAt(e);if(cell)applyCell(...cell,false);},{passive:false});
  cv.addEventListener('touchend',()=>{painting=false;});
  window.PF={
    setAlgo(a){algo=a;['BFS','DFS','A*'].forEach(x=>{const id='btn-'+(x==='A*'?'AS':x);document.getElementById(id).classList.toggle('active',x===a);});},
    setMode(m){mode=m;['wall','start','end'].forEach(x=>{document.getElementById('mode-'+x).classList.toggle('active',x===m);});msg({wall:'Click/drag to draw walls · Right-click to erase',start:'Click a cell to place the start node',end:'Click a cell to place the end node'}[m]);},
    run:runViz,resetPath,clearAll
  };
  function addWalls(){const segs=[[[2,20],[18,20]],[[10,20],[10,34]],[[3,10],[3,18]],[[3,10],[15,10]],[[5,32],[22,32]],[[20,22],[20,32]],[[22,12],[22,26]],[[14,14],[14,20]]];for(const[[r1,c1],[r2,c2]]of segs){if(r1===r2){for(let c=Math.min(c1,c2);c<=Math.max(c1,c2);c++)if(!(r1===SR&&c===SC)&&!(r1===ER&&c===EC))grid[r1][c]=1;}else{for(let r=Math.min(r1,r2);r<=Math.max(r1,r2);r++)if(!(r===SR&&c1===SC)&&!(r===ER&&c1===EC))grid[r][c1]=1;}}}
  initGrid();addWalls();draw();
})();
</script>
"""

display(HTML(html))