(function(root,factory){
  if(typeof module!=='undefined'&&module.exports)module.exports=factory(require('./risk-weights.js'));
  else root.DeadlineRisk=factory(root.DeadlineRiskWeights);
})(typeof window!=='undefined'?window:globalThis,function(weights){
  'use strict';
  function predict(days,hours,parallel) {
    if(!Number.isInteger(days)||days<0||days>14||
       !Number.isInteger(hours)||hours<1||hours>24||
       !Number.isInteger(parallel)||parallel<0||parallel>12)
      throw new RangeError('Допустимые значения: 0–14 дней, 1–24 часа, 0–12 других задач.');
    const logit=weights.intercept+weights.coefficients.reduce((sum,w,i)=>sum+w*[days,hours,parallel][i],0);
    return 1/(1+Math.exp(-logit));
  }
  function level(p) {
    return p>=0.65 ? {id:'high',label:'Высокий',tip:'Разбейте задачу на этапы и забронируйте время для первого шага.'} :
      p>=0.35 ? {id:'medium',label:'Средний',tip:'Запланируйте время на задачу и проверку результата.'} :
      {id:'low',label:'Низкий',tip:'Сохраните план и оставьте резерв времени.'};
  }
  return {predict,level,version:weights.version};
});
