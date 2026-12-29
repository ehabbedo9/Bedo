import * as T from 'three';
// A set is one mesh with one texture. Interiors carry finished light; outdoor pieces carry albedo + contact shade and are lit live.
const tl = new T.TextureLoader();
const tex = async (url, srgb, aniso = 4) => { const t = await tl.loadAsync(url); t.flipY = false; if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = aniso; return t; };
// The bake is stored as displayed; undo the film curve so the film pass shows it as it was baked.
const INV = 'vec3 invFilm( vec3 y ){ y = min( y, vec3( .985 ) ); vec3 a = 2.51 - 2.43*y, b = .03 - .59*y, c = -.14*y; return ( -b + sqrt( max( b*b - 4.*a*c, 0. ) ) ) / ( 2.*a ); }';
export async function loadSet(L, base, name, { baked = false, rough = 0.93, color = 0xffffff, env = 0.8 } = {}) {
  const [g, map, nor] = await Promise.all([L.loadAsync(`${base}${name}.glb`), tex(`${base}${name}.webp`, true), baked ? null : tex(`${base}${name}_n.webp`, false, 2)]);
  let mat; const u = { gain: { value: 1 }, flick: { value: 0 }, tint: { value: new T.Vector3(1, 1, 1) } };
  if (baked) {
    mat = new T.MeshBasicMaterial({ map, side: T.DoubleSide, toneMapped: false });
    mat.onBeforeCompile = (s) => { Object.assign(s.uniforms, u); s.fragmentShader = s.fragmentShader.replace('void main() {', `uniform float gain, flick; uniform vec3 tint; ${INV}\nvoid main() {`).replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb = invFilm( diffuseColor.rgb ); float warm = clamp( ( diffuseColor.r - diffuseColor.b ) * 4., 0., 1. ); diffuseColor.rgb *= gain * tint * ( 1. + flick * warm );'); };
    mat.customProgramCacheKey = () => 'baked2';
  } else mat = new T.MeshStandardMaterial({ map, normalMap: nor, roughness: rough, color, envMapIntensity: env, side: T.DoubleSide });
  mat.userData.u = u; const root = new T.Group(); root.name = name; const extra = [];
  g.scene.updateMatrixWorld(true);
  g.scene.traverse((n) => { if (n.isMesh && n.material.name.startsWith('Baked')) { const m = new T.Mesh(n.geometry, mat); m.castShadow = m.receiveShadow = !baked; m.name = name; root.add(m); } else if (n.isMesh) extra.push(n); });
  return { root, mat, u, extra, geo: root.children[0]?.geometry, dispose() { map.dispose(); nor?.dispose(); mat.dispose(); root.traverse((n) => n.geometry?.dispose()); root.removeFromParent(); } };
}
// Olive foliage: cards with normals that point away from the crown, so light rolls over the whole tree.
export async function leaves(base, mesh) {
  const map = await tl.loadAsync(`${base}olive.webp`); map.colorSpace = T.SRGBColorSpace; map.anisotropy = 4; map.flipY = false;
  const m = new T.MeshStandardMaterial({ map, color: 0x8d9468, alphaTest: 0.4, alphaToCoverage: true, side: T.DoubleSide, roughness: 0.9, vertexColors: true, envMapIntensity: 0.6 }); const time = { value: 0 };
  m.onBeforeCompile = (s) => { s.uniforms.time = time; s.vertexShader = s.vertexShader.replace('void main() {', 'uniform float time;\nvoid main() {').replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed += vec3( sin( time * 1.3 + position.x * 2. + position.y * 3. ), .4 * sin( time * 1.9 + position.z * 4. ), cos( time * 1.1 + position.z * 2. ) ) * .018;'); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', T.ShaderChunk.normal_fragment_begin.replace(/faceDirection = [^;]+;/, 'faceDirection = 1.;')).replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.directSpecular *= .3;'); };
  const o = new T.Mesh(mesh.geometry, m); o.castShadow = true; o.receiveShadow = true; o.customDepthMaterial = new T.MeshDepthMaterial({ depthPacking: T.RGBADepthPacking, map, alphaTest: 0.4 }); o.userData.time = time; o.name = 'leaves'; return o;
}
