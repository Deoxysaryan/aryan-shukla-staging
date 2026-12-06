const [overview,audit,fees,leadership,,nng,training,workshops,ai,mentoring,contact,website,destination,mama,seo,experience] = [
 "I help founders find what’s holding back sales, set marketing priorities and lead the work. I also mentor founders and train students.",
 "I review your offer, ads, website and sales follow-up together. You get a list of fixes in priority order, who owns each one and how to measure progress.",
 "The marketing audit is paid. Tell me what you want to solve on WhatsApp. I’ll ask a few questions before we arrange a call and discuss scope and fees.",
 "I can lead your team and agencies as a system integrator, by project or on a monthly retainer. M2M can handle the parts your team can’t cover.",
 "Before increasing spend, I’d compare the promise in your ad with the page buyers see and what they tell sales. Rido Sports: Meta cost per form lead fell 68% from June to August 2026 for flooring adhesive. These were enquiries, not orders.",
 "For NNG, I coordinated content, campaigns and the website. Meta recorded 673 lead events, including 54 for hiring. These aren’t sales or unique buyers.",
 "You can join through college, a paid cohort or one-to-one mentoring. We practise marketing, sales, project management, communication and soft skills.",
 "I run workshops for universities and incubators. In a founder session, teams can build a dashboard of five growth numbers and decide what to fix first.",
 "Bring a task you repeat each week. I’ll show you how to brief an AI tool, check its claims and turn the draft into something you can use.",
 "In one-to-one mentoring, we can work on who to sell to, where to spend next or how to get your team and agency working to one plan.",
 "Message me on WhatsApp or email marketing@scalewitharyan.com. A few questions on WhatsApp come first, then a call. I work online and in person, in India and internationally.",
 "I start with what the buyer needs to decide. M2M can build the website or landing page and connect it to your enquiry process.",
 "I start with who should choose you and why. For Destination Pick, we repositioned the brand around weddings, built destination pages and automated lead follow-up.",
 "I look at what people do with the content. For Mamabefit, Instagram saves rose from 134 in May to 1,057 in June 2026.",
 "I check whether search engines can find your key pages and whether those pages answer the questions buyers ask before they enquire.",
 "50+ brands across M2M and prior roles. Marketing leadership by project or monthly. Individual student cohorts are paid. No fee amounts published.",
];

const unknown = "I can’t verify that from the approved information about Aryan’s work.";
const cases = [
 [/\brido(?: sports)?\b/, "Rido Sports: Meta cost per form lead fell 68% from June to August 2026 for flooring adhesive. These were enquiries, not orders."],
 [/\b(?:nng|narayani)\b/, nng],
 [/\bmama\s*be\s*fit\b/, mama],
 [/\bdestination pick\b/, destination]
];
const checks = {
 ads: "Compare the promise in your ad with the landing page and what callers actually ask for. Where do they differ?",
 sales: "Review recent enquiries and mark the last step each buyer completed. Where do most conversations stop?",
 page: "Try submitting an enquiry on mobile and check whether it reaches sales. Which step creates friction?",
 search: "Check whether your key pages are indexed and answer buyer questions. Which page lost traffic?",
 content: "Compare saves and enquiries across posts on the same topic. Which posts prompted buyers to reach out?"
};

async function answer(question,history,env){
 const q=question.normalize('NFKC').toLowerCase().trim();
 const agency=/\b(?:agency|agencies|m2m|team|outsource\w*|execution|solo|market2marketing)\b/.test(q);
 if(/guarant|promis|assur|risk.free|refund|commit to/.test(q))
  return "I don’t guarantee jobs, sales, returns or timelines.";
 if(!/buyers?|customers?|after (?:a |the )?(?:quote|pricing)|ad costs?/.test(q)&&/\b(?:pric\w*|costs?|fees?|charges?|paid|free|rates?|discount\w*|pricing|how much|quote me|rupees|inr|kitna)\b|[₹$]/.test(q))
  return "Marketing audits and individual student cohorts are paid. No fee amounts are published. Discuss scope and fees on WhatsApp. Results aren’t guaranteed.";
 const matched=cases.filter(([pattern])=>pattern.test(q));
 if(matched.length>1)return unknown;
 if(matched.length)return matched[0][1];
 if(/example|case stud|client|portfolio|testimonial|proof|success stor|metrics?|results?|worked (?:at|with)|\broas\b/.test(q))
  return /^(?:show me )?(?:examples?|case studies|clients?|portfolio)\??$/.test(q)
   ? "I can share approved examples for Rido Sports, NNG, Destination Pick and Mamabefit." : unknown;
 if(/\bapps?\b/.test(q))return "Yes, I build apps with my team at M2M. My portfolio includes 10+ apps and 30+ websites.";
 if(/\bm2m\b|agency behind|who (does|delivers|handles)|outsourc/.test(q))return "M2M is my agency. I lead the work and my team at M2M handles execution when needed.";
 if(/how many|capacity|group size|maximum|limit|how long/.test(q)&&!/how many brands/.test(q))return "I’ll need to understand the scope before confirming that. Please ask me on WhatsApp.";
 if(agency&&!/leads|sales|struggl|stuck/.test(q))return leadership;
 if(/\b(?:hire|book|contact|reach (?:you|aryan)|email|phone|whatsapp|call you|location)\b/.test(q))return contact;
 if(/\baudit\w*\b/.test(q))return audit;
 if(/job|placement/.test(q))return "I offer mentoring on career direction and workplace challenges, not a job or placement guarantee.";
 if(/workshop|incubator|universit/.test(q))return workshops;
 if(/student|college|cohort|course|training/.test(q))return training;
 if(/mentor|one.to.one/.test(q))return mentoring;
 if(/\bai\b/.test(q))return ai;
 if(/how many brands|experience/.test(q))return experience;
 if(/(?:build|design|develop|make|create).*?(?:site|landing page)/.test(q))return website;
 if(/services|what do you do|who (?:are you|is aryan)|what can you|system integrator|retainer|leadership/.test(q))return overview+" "+leadership;
 if(/\bseo\b/.test(q)&&!/low|drop|lost|problem/.test(q))return seo;
 const prior=history.slice(-2).map(p=>typeof p?.question==='string'?p.question.slice(0,240):'').join(' ');
 const context=q+' '+prior;
 if(/\b(write|draft|compose)\b/.test(q))
  return /quote|quotation/i.test(context)?"Hi, just following up on the quote I sent. Is there anything you’d like me to clarify?":unknown;
 if(!/leads?|sales|buyers?|conver|traffic|ads?\b|website|landing page|enquir|follow.up|instagram|marketing|seo|quote/i.test(context))return unknown;
 // Generated advice is limited to diagnostic actions and questions, never claims about Aryan.
 const words = new Set(('check compare review trace test ask look start map read find track note see try follow up list mark identify count measure separate split group against at by for the a an each your last recent first next same different before after between with and or to from on in of where when how what which why do does did are is can you they them their it most many any more fewer than through until as if whether then rather who whom about out into without actually only still get got make made want need expect expected say said hear heard ask asked asking match matches stop stopped leave leaving drop off stall lose lost reach reached respond response reply replied contact contacted buy bought book booked pay paid click clicked clicking request requested send sent receive received open visit visited fill submit submitted complete completed take took change changed happen happens see saw show shows promise offer message words price pricing budget source sources traffic search results keywords query mobile desktop phone website site pages page landing form forms fields button link links steps step point friction path funnel process quality conversations conversation buyers buyer prospects prospect customers customer audience lead leads qualified enquiries enquiry questions question sales calls call team time delay times ad ads spend campaign campaigns post posts content topic saves quote quotes objections feedback reasons reason whatsapp email replies order orders about value process call action interest signup rate conversion dropoff visitors entering leaving receiving expecting hear happening responding barriers friction benefit goal offering company before reaching comparing potential feedback lose losing concerns specific hesitation interested audience target path journey causes changes most often between experience high low people who abandon abandonments stops next take reason customers product service services objections address clicks filling out receive understand missing information reduce improve purchase making decision decides decision source offer quality generating quotes submitted lead followup paying paying bookings followups signups channel channels stage stages').split(' '));
 const messages=[
  {role:'system',content:'You are a marketing coach. Give one practical action then ask one specific follow-up about the visitor’s situation. Plain English only. No names, numbers, promises or personal facts. Example: Review recent sales calls. What objections do buyers mention after the quote?'},
  {role:'user',content:JSON.stringify({prior,question})}
 ];
 try{
  const {response}=await env.AI.run('@cf/meta/llama-3.1-8b-instruct-fast',{messages,max_tokens:90,temperature:0.3});
  const advice=response.trim().replace(/\s+/g,' ').replace(/^"|"$/g,'');
  // Retain only safe marketing noun phrases, even when the model adds extra prose.
  const topics = /\b(?:landing page|contact form|pricing page|ad copy|website traffic|sales process|sales calls?|sales funnel|ad clicks|customer feedback|buyer feedback|pricing|follow.up|quote|enquiry form|checkout|ad targeting|search terms|ad campaign|lead quality|customer objections|call to action|conversion rate|customer journey|form fields|social media|website|enquiries|ads|content|messages|sales|leads|buyers|customers|traffic|clicks|offer|page|form|objections|budget|audience)\b/g;
  const focus = [...new Set(advice.toLowerCase().replace(/follow.up/g,'follow-up').match(topics)||[])].filter(x=>/^[a-z -]+$/.test(x));
  if(/^(Check|Compare|Review|Trace|Test|Ask|Look|Track|Identify|Follow|Note|Find|Start) [a-z ,]{8,140}\. (What|Where|When|How|Which|Do) [a-z ,]{6,110}\?$/.test(advice)
     && advice.toLowerCase().match(/[a-z]+/g).every(word=>words.has(word)))return advice;
  const follow = advice.match(/(?:^|[.?!] )(What|Where|When|How|Which|Do) [a-z ,]{6,110}\?$/)?.[0].replace(/^[.?!] /,'');
  if(follow && follow.toLowerCase().match(/[a-z]+/g).every(w=>words.has(w)))return 'Trace the last step your buyers completed. '+follow;
  if(focus.length){
   const topic=focus[0];
   const action=/pricing|quote|follow-up|sales|objections/.test(context)?'Look at the last conversation before each buyer went quiet.':/ad |ads|clicks/.test(context)?'Compare the ad with the first thing a buyer sees after clicking.':'Walk through the enquiry process as a first-time buyer.';
   return action+' What have you noticed about your '+topic+' so far?';
  }
 }catch{}
 return /ads?\b/.test(q)?checks.ads:/website|page/.test(q)?checks.page:/instagram|content/.test(q)?checks.content:checks.sales;
}
export default {
 async fetch(req,env){
  const origin=req.headers.get('Origin');
  if(!['https://deoxysaryan.github.io','https://scalewitharyan.com','https://www.scalewitharyan.com'].includes(origin))return new Response(null,{status:403});
  if(req.headers.get('Origin')!==origin||new URL(req.url).pathname!='/ask')return new Response(null,{status:403});
  const headers={'Access-Control-Allow-Origin':origin,'Access-Control-Allow-Headers':'Content-Type','Access-Control-Allow-Methods':'POST','Cache-Control':'no-store','Content-Type':'application/x-ndjson'};
  const end=status=>new Response(null,{status,headers});
  if(req.method==='OPTIONS')return end(204);
  if(req.method!=='POST'||Number(req.headers.get('Content-Length')||Infinity)>10000)return end(400);
  if(!(await env.LIMIT.limit({key:req.headers.get('CF-Connecting-IP')||'unknown'})).success)return end(429);
  try{
   const {question,history=[]}=await req.json();
   if(typeof question!=='string'||!question.trim()||question.length>240||!Array.isArray(history))return end(400);
   const response=await answer(question,history,env);
   return new Response(JSON.stringify({text:response.trim()})+'\n{"done":true}\n',{headers});
  }catch{return end(503)}
 }
};
