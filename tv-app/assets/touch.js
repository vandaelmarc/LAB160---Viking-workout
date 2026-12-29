// Tablet en telefoon: de webapp blijft zoals ze is, enkel de terugknop en het pauzeren komen van Android.
(function(){
if(window.LTV)return;
var q=function(i){return document.getElementById(i)},cl=document.body.classList;
Element.prototype.requestFullscreen=undefined; // de app valt dan terug op haar eigen schermvullende stand
window.LTV={touch:true,key:function(){},say:function(){},
 back:function(){
  if(W.on){q("wstop").click();return true}
  if(!q("wend").hidden){q("wclose").click();return true}
  if(cl.contains("lb")){q("libback").click();return true}
  if(cl.contains("st")){q("stback").click();return true}
  return false},
 hold:function(){if(W.on&&playing){q("play").click();fsSync()}vStop();return true},
 wake:function(){}};
console.log("LAB160TV klaar (aanraken) "+navigator.userAgent);
})();
