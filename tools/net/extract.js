const fs=require('fs'),s=fs.readFileSync('../../index.html','utf8');
const cut=(a,b)=>{const i=s.indexOf(a),j=s.indexOf(b,i);if(i<0||j<0)throw a;return s.slice(i,j)};
fs.writeFileSync('core.js',cut('const arrTerms = ','// The order of the work of every array')+'\n'+cut('const FWD_MAKE = ','// ================= PATHS OF THE CURRENT')+`
// input of the network: rows at fixed depths, columns every half spacing (the same text is used in the program)
const NET_IN = ${fs.readFileSync('netin.js','utf8')};
module.exports={FWD,arrayQuads,NET_IN};`);
