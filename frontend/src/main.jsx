import React,{useEffect,useState} from "react";
import {createRoot} from "react-dom/client";
import "./style.css";

const cats=["electronics","clothing","grocery"], statuses=["Pending","Processing","Completed","Failed"];
async function api(path,init={}){
  const res=await fetch("/api/"+path,init);
  if(!res.ok) throw Error(path+" · "+res.status+" "+(await res.text()).slice(0,240));
  return {value:await res.json(),instance:res.headers.get("x-backend-instance")};
}
function Table({heads,rows}){
  return <div className="scroll"><table><thead><tr>{heads.map(h=><th key={h}>{h}</th>)}</tr></thead>
    <tbody>{rows.map((row,i)=><tr key={i}>{row.map((x,j)=><td key={j}>{x??"—"}</td>)}</tr>)}</tbody></table>
    {!rows.length&&<p>No observations yet.</p>}</div>;
}
function App(){
  const [data,setData]=useState({}),[errors,setErrors]=useState([]),[page,P]=useState(1),
    [category,C]=useState(""),[status,S]=useState(""),[key,K]=useState(""),[form,F]=useState(null),
    [notice,N]=useState(""),[refresh,R]=useState(0);
  useEffect(()=>{
    let live=true,timer; const abort=new AbortController();
    async function poll(){
      const paths=["stats","generator/status","kafka/stats","orders?"+new URLSearchParams({page,...(category&&{category}),...(status&&{status})})];
      const result=await Promise.allSettled(paths.map(p=>api(p,{signal:abort.signal})));
      if(!live)return;
      const next={}, errs=[];
      result.forEach((r,i)=>{if(r.status==="fulfilled"){
        next[["s","g","k","o"][i]]=r.value.value;
        if(i===0)next.host=r.value.instance;
      }else errs.push(r.reason.message)});
      setData(next);setErrors(errs);
      if(next.g)F(old=>old??next.g.config);
      timer=setTimeout(poll,2500);
    } poll();return()=>{live=false;clearTimeout(timer);abort.abort()};
  },[page,category,status,refresh]);
  const {s,g,k,o,host}=data, m=g?.metrics??{},cache=s?.cache;
  async function control(action){
    try{await api("generator/"+action,{method:"POST",headers:{"X-Admin-Key":key,"Content-Type":"application/json"},
      ...(action==="config"&&{body:JSON.stringify(form)})});N("Saved · "+action);R(x=>x+1)}
    catch(e){N(e.message)}
  }
  const metric=(name,value)=><div key={name}><small>{name}</small><strong>{value??"—"}</strong></div>;
<<<<<<< HEAD
  const num=(field,label,max,min=0)=><label>{label}<input type="number" min={min} max={max} value={form[field]}
=======
<<<<<<< HEAD
  const num=(field,label,max,min=0)=><label>{label}<input type="number" min={min} max={max} value={form[field]}
=======
  const num=(field,label,max)=><label>{label}<input type="number" min="0" max={max} value={form[field]}
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
    onChange={e=>F({...form,[field]:Number(e.target.value)})}/></label>;
  return <main><header><b>OrderFlow <i>Lite</i></b><span>Operations dashboard</span></header>
    <h1>Order activity</h1><p>API instance <code>{host??"—"}</code> · Rates use the last 10 seconds</p>
    {errors.map(e=><aside role="alert" key={e}>{e}</aside>)}
    <div className="metrics">{metric("Total orders",s&&Object.values(s.status).reduce((a,b)=>a+b,0))}
    {statuses.map(x=>metric(x,s?(s.status[x]??0):null))}
    {metric("Incoming / s",s?.rates.incoming)}{metric("Processed / s",s?.rates.processed)}</div>
    <div className="grid"><section><h2>Traffic generator</h2><p>{!g?"Unavailable":!g.allowed?"Disabled by deployment":!g.online?"Offline":g.running?"Running":"Paused"}</p>
    <div className="metrics">{["generated","attempts","success","failed","success_per_s"].map(x=>metric(x.replaceAll("_"," "),m[x]))}</div>
<<<<<<< HEAD
    {form&&<><div className="inputs"><label>Orders per second<input list="rates" type="number" min="1" max={g?.max_rate} value={form.rate}
      onChange={e=>F({...form,rate:Number(e.target.value)})}/><datalist id="rates">{[1,2,5,10,50,100].filter(n=>n<=(g?.max_rate??500)).map(n=><option key={n}>{n}</option>)}</datalist></label>
    {num("duration","Duration (s, 0 = continuous)",86400)}{num("spike_rate","Initial spike / s",g?.max_rate??500,1)}{num("spike_seconds","Spike duration (s)",300)}
=======
<<<<<<< HEAD
    {form&&<><div className="inputs"><label>Orders per second<input list="rates" type="number" min="1" max={g?.max_rate} value={form.rate}
      onChange={e=>F({...form,rate:Number(e.target.value)})}/><datalist id="rates">{[1,2,5,10,50,100].filter(n=>n<=(g?.max_rate??500)).map(n=><option key={n}>{n}</option>)}</datalist></label>
    {num("duration","Duration (s, 0 = continuous)",86400)}{num("spike_rate","Initial spike / s",g?.max_rate??500,1)}{num("spike_seconds","Spike duration (s)",300)}
=======
<<<<<<< HEAD
    {form&&<><div className="inputs"><label>Orders per second<input list="rates" type="number" min="1" max={g?.max_rate} value={form.rate}
      onChange={e=>F({...form,rate:Number(e.target.value)})}/><datalist id="rates">{[1,2,5,10,50,100].filter(n=>n<=(g?.max_rate??500)).map(n=><option key={n}>{n}</option>)}</datalist></label>
    {num("duration","Duration (s, 0 = continuous)",86400)}{num("spike_rate","Initial spike / s",g?.max_rate??500)}{num("spike_seconds","Spike duration (s)",300)}
=======
    {form&&<><div className="inputs"><label>Orders per second<input list="rates" type="number" min="1" value={form.rate}
      onChange={e=>F({...form,rate:Number(e.target.value)})}/><datalist id="rates">{[5,10,50,100].map(n=><option key={n}>{n}</option>)}</datalist></label>
    {num("duration","Duration (s, 0 = continuous)",86400)}{num("spike_rate","Initial spike / s",500)}{num("spike_seconds","Spike duration (s)",300)}
>>>>>>> 29e7754b5dfa2f15969c26ba702eeda16855e852
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
    {cats.map((c,i)=><label key={c}>{c} %<input type="number" value={form.weights[i]} onChange={e=>F({...form,weights:form.weights.map((v,j)=>j===i?Number(e.target.value):v)})}/></label>)}
    <label>Admin key<input type="password" autoComplete="off" value={key} onChange={e=>K(e.target.value)}/></label></div>
    <div className="actions">{["config","start","stop"].map(a=><button key={a} disabled={!key||!g?.allowed} onClick={()=>control(a)}>{a==="config"?"Apply settings":a}</button>)}</div></>}
    <p aria-live="polite">{notice}</p></section>
    <section><h2>Category volume</h2>{cats.map(c=><div key={c} className="bar"><span>{c}</span><b>{s?.category[c]??"—"}</b><progress value={s?.category[c]??0} max={Math.max(1,...Object.values(s?.category??{}))}/></div>)}
    <h2>NGINX distribution</h2><Table heads={["Instance","HTTP requests","Orders accepted"]} rows={[...new Set([...Object.keys(s?.http??{}),...Object.keys(s?.instance??{})])].sort().map(i=>[i,s?.http?.[i],s?.instance[i]??0])}/>
    <h2>Redis cache</h2><p>{cache? (cache.hit??0)+" hits · "+(cache.miss??0)+" misses · "+(100*Number(cache.hit??0)/Math.max(1,Number(cache.hit??0)+Number(cache.miss??0))).toFixed(1)+"% hit ratio":"Unavailable"}</p></section></div>
    <section><h2>Live orders</h2><div className="actions">{[[category,C,cats,"categories"],[status,S,statuses,"statuses"]].map(([v,fn,opts,label])=>
    <select key={label} aria-label={label} value={v} onChange={e=>{fn(e.target.value);P(1)}}><option value="">All {label}</option>{opts.map(x=><option key={x}>{x}</option>)}</select>)}</div>
    <Table heads={["Order","Customer","Product","Category","Status","Topic","Partition","Consumer","Backend","Received (UTC)"]} rows={(o?.items??[]).map(x=>[x.id,x.customer_id,x.product_name,x.category,x.status,x.topic,x.partition,x.consumer_id,x.instance,x.created_at])}/>
    <div className="actions"><button disabled={page<=1} onClick={()=>P(page-1)}>Previous</button>Page {page}<button disabled={!o?.has_next} onClick={()=>P(page+1)}>Next</button></div></section>
<<<<<<< HEAD
    <section><h2>Kafka partitions</h2><p>Analytics counts unique observed events. Partition numbers come from the broker. A dash means a lag reading is unavailable.</p>
    <Table heads={["Topic","Partition","Analytics events","Last observed offset","Processing group","Group lag","Analytics lag","Processing workers (orders)"]} rows={(k?.topics??[]).flatMap(t=>(k.partitions?.[t]??[]).map(p=>{
=======
<<<<<<< HEAD
    <section><h2>Kafka partitions</h2><p>Analytics counts unique observed events. Partition numbers come from the broker. A dash means a lag reading is unavailable.</p>
    <Table heads={["Topic","Partition","Analytics events","Last observed offset","Processing group","Group lag","Analytics lag","Processing workers (orders)"]} rows={(k?.topics??[]).flatMap(t=>(k.partitions?.[t]??[]).map(p=>{
=======
<<<<<<< HEAD
    <section><h2>Kafka partitions</h2><p>Analytics counts unique observed events. Partition numbers come from the broker. A dash means a lag reading is unavailable.</p>
    <Table heads={["Topic","Partition","Analytics events","Last observed offset","Processing group","Group lag","Analytics lag","Processing workers (orders)"]} rows={(k?.topics??[]).flatMap(t=>(k.partitions?.[t]??[]).map(p=>{
=======
    <section><h2>Kafka partitions</h2><p>Analytics counts unique observed events. Inspect live assignments and lag in Kafka UI.</p>
    <Table heads={["Topic","Partition","Analytics events","Last observed offset","Processing group","Group lag","Analytics lag","Processing workers (orders)"]} rows={(k?.topics??[]).flatMap(t=>[0,1,2].map(p=>{
>>>>>>> 29e7754b5dfa2f15969c26ba702eeda16855e852
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
      const a=k.analytics.find(x=>x.topic===t&&x.partition===p),group=cats.includes(t.split(".")[1])?t.split(".")[1]+"-processing-group":"analytics-group";
      return [t,p,a?.events??0,a?.last_offset,group,k.lag[group+'/'+t+'/'+p],k.lag['analytics-group/'+t+'/'+p],k.workers.filter(x=>x.topic===t&&x.partition===p).map(x=>x.consumer_id+" ("+x.n+")").join(", ")||"—"];
    }))}/></section><section><h2>PostgreSQL partitions</h2><Table heads={["Partition","UTC bounds","Orders"]} rows={(s?.partitions??[]).map(x=>[x.name,x.bounds,x.n])}/></section>
  </main>;
}
createRoot(document.getElementById("root")).render(<App/>);
