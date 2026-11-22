// Offline conversion only. The finished card has no runtime loader or network dependency.
const fs=require('node:fs'),path=require('node:path');
const {MeshoptDecoder:meshopt}=require('meshoptimizer');
const buildDir=path.join(__dirname,'build');
const basisDir=path.dirname(require.resolve('three/examples/jsm/libs/basis/basis_transcoder.wasm'));
async function run(){
  await meshopt.ready;
  fs.mkdirSync(buildDir,{recursive:true});
  // Basis Universal ships a UMD decoder inside Three's ES module package.
  const decoder=path.join(buildDir,'basis_transcoder.cjs');
  fs.copyFileSync(path.join(basisDir,'basis_transcoder.js'),decoder);
  const basis=await require(decoder)({wasmBinary:fs.readFileSync(path.join(basisDir,'basis_transcoder.wasm'))});
  basis.initializeBasis();
  for(const name of ['santa','reindeer']){
    const dir=path.join(buildDir,name);
    fs.mkdirSync(dir,{recursive:true});
    const glb=fs.readFileSync(path.join(__dirname,'models',name+'.glb')),jlen=glb.readUInt32LE(12);
    const doc=JSON.parse(glb.subarray(20,20+jlen)),bin=glb.subarray(28+jlen);
    const decoded=[];
    for(const v of doc.bufferViews){
      const ext=v.extensions?.EXT_meshopt_compression;
      if(ext){
        const dst=new Uint8Array(v.byteLength);
        meshopt.decodeGltfBuffer(dst,ext.count,ext.byteStride,bin.subarray(ext.byteOffset||0,(ext.byteOffset||0)+ext.byteLength),ext.mode,ext.filter);
        decoded.push(dst);
      }else decoded.push(bin.subarray(v.byteOffset||0,(v.byteOffset||0)+v.byteLength));
    }
    const mat=doc.materials[0],tex=doc.textures[mat.pbrMetallicRoughness.baseColorTexture.index];
    for(const [role,t] of [['color',tex],['normal',doc.textures[mat.normalTexture.index]]]){
      const source=t.extensions.KHR_texture_basisu.source;
      const file=new basis.KTX2File(new Uint8Array(decoded[doc.images[source].bufferView]));
      const w=file.getWidth(),h=file.getHeight(),rgba=new Uint8Array(w*h*4);
      if(!file.startTranscoding()||!file.transcodeImage(rgba,0,0,0,13,0,-1,-1))throw Error('texture '+name);
      fs.writeFileSync(path.join(dir,role+'.rgba'),rgba);
      fs.writeFileSync(path.join(dir,role+'.json'),JSON.stringify([w,h]));
      file.close();file.delete();
    }
    let off=0;
    for(let i=0;i<doc.bufferViews.length;i++){
      doc.bufferViews[i].byteOffset=off;off+=decoded[i].length;
    }
    fs.writeFileSync(path.join(dir,'mesh.bin'),Buffer.concat(decoded));
    fs.writeFileSync(path.join(dir,'mesh.json'),JSON.stringify(doc));
  }
}
run().catch(err=>{console.error(err);process.exitCode=1;});
