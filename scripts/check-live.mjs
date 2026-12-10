import diagnostics from '../api/diagnostics.js';
let result;const res={setHeader(){},status(){return this},json(j){result=j}};await diagnostics({method:'GET'},res);console.log(JSON.stringify(result,null,2));if(!result.checks.every(x=>x.ok))process.exitCode=1;
