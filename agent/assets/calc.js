(function(){
function $(i){return document.getElementById(i)}
function n(i){var v=parseFloat($(i).value);return isNaN(v)?0:v}
function usd(x){return "$"+Math.round(x).toLocaleString("en-US")}
function usd2(x){return "$"+x.toLocaleString("en-US",{minimumFractionDigits:2,maximumFractionDigits:2})}
function show(id,html){var o=$(id+"-out");o.style.display="block";o.innerHTML=html}
function bind(id,fn){var f=$(id);if(!f)return;f.addEventListener("submit",function(e){e.preventDefault();fn()});}
bind("calc",function(){
 var p=n("p"),m=n("m"),r=n("r")/100/12,y=Math.round(n("y")),k=y*12,bal=p,i;
 for(i=0;i<k;i++){bal=bal*(1+r)+m}
 var c=p+m*k;
 show("calc","<strong>Estimated balance after "+y+" years: "+usd(bal)+"</strong><br>Total you contribute: "+usd(c)+"<br>Estimated growth: "+usd(bal-c));
});
bind("savings",function(){
 var g=n("g"),c=n("c"),r=n("r")/100/12,months=Math.max(1,Math.round(n("y")*12));
 var fvc=c*Math.pow(1+r,months),need=g-fvc,pay;
 if(need<=0){show("savings","<strong>You are already on track.</strong> Your current savings could grow to "+usd(fvc)+" by then without adding more.");return}
 pay=r===0?need/months:need*r/(Math.pow(1+r,months)-1);
 show("savings","<strong>Save about "+usd2(pay)+" per month</strong> for "+months+" months.<br>Total you deposit: "+usd(pay*months)+"<br>Interest you could earn: "+usd(g-c-pay*months));
});
function payoff(b,apr,pay){
 var r=apr/100/12,months=0,interest=0;
 if(pay<=b*r&&b>0)return null;
 while(b>0.005&&months<1200){var i=b*r;interest+=i;b=b+i-pay;months++}
 return {months:months,interest:interest};
}
bind("debt",function(){
 var b=n("b"),a=n("a"),p=n("p"),x=n("x");
 var base=payoff(b,a,p);
 if(!base){show("debt","<strong>Your payment is too low.</strong> It does not cover the monthly interest, so the balance would never shrink. Increase the payment.");return}
 var h="<strong>Payoff in "+Math.floor(base.months/12)+" years and "+(base.months%12)+" months</strong> ("+base.months+" payments).<br>Total interest: "+usd(base.interest);
 if(x>0){var fast=payoff(b,a,p+x);h+="<br><br><strong>With "+usd(x)+" extra each month:</strong> "+Math.floor(fast.months/12)+" years and "+(fast.months%12)+" months, interest "+usd(fast.interest)+".<br>You save "+usd(base.interest-fast.interest)+" in interest and "+(base.months-fast.months)+" months."}
 show("debt",h);
});
bind("retire",function(){
 var age=n("age"),ret=n("ret"),bal=n("bal"),mon=n("mon"),r=n("rate")/100/12,inf=n("inf")/100;
 var yrs=ret-age;if(yrs<=0){show("retire","Retirement age must be higher than your current age.");return}
 var k=Math.round(yrs*12),i;for(i=0;i<k;i++){bal=bal*(1+r)+mon}
 var real=bal/Math.pow(1+inf,yrs),contrib=n("bal")+mon*k;
 show("retire","<strong>Estimated savings at "+ret+": "+usd(bal)+"</strong><br>In today's dollars (after inflation): about "+usd(real)+"<br>Total you contribute: "+usd(contrib)+"<br><br>Rule-of-thumb first-year income at 4%: about "+usd(bal*0.04)+" per year ("+usd(real*0.04)+" in today's dollars).");
});
bind("budget",function(){
 var inc=n("inc");if(inc<=0){show("budget","Enter your monthly take-home pay.");return}
 var h="<strong>Target split of "+usd(inc)+":</strong><br>Needs (50%): "+usd(inc*.5)+"<br>Wants (30%): "+usd(inc*.3)+"<br>Savings and debt (20%): "+usd(inc*.2);
 var an=$("an").value,aw=$("aw").value,as=$("as").value;
 if(an!==""||aw!==""||as!==""){
  var N=n("an"),W=n("aw"),S=n("as");
  h+="<br><br><strong>Your actual split:</strong><br>Needs: "+usd(N)+" ("+Math.round(N/inc*100)+"%)<br>Wants: "+usd(W)+" ("+Math.round(W/inc*100)+"%)<br>Savings and debt: "+usd(S)+" ("+Math.round(S/inc*100)+"%)";
  var left=inc-N-W-S;h+="<br>Unassigned: "+usd(left);
 }
 show("budget",h);
});
})();
