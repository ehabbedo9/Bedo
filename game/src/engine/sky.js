import * as T from 'three';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
// A photographed place: the panorama is projected on a ground disc and a dome that share the tripod's viewpoint,
// so the ground under the characters has correct perspective, and the matching light probe and sun light them.
const EYE = 1.62, R = 70;
export async function loadSky(renderer, base, name, { yaw = 0, maxW = 6144 } = {}) {
  const tl = new T.TextureLoader(), [info, band, lo, hdr] = await Promise.all([fetch(`${base}${name}.json`).then((r) => r.json()), tl.loadAsync(`${base}${name}.webp`), tl.loadAsync(`${base}${name}_lo.webp`), new HDRLoader().loadAsync(`${base}${name}.hdr`)]);
  const cap = Math.min(maxW, renderer.capabilities.maxTextureSize);
  if (band.image.width > cap) { const c = document.createElement('canvas'); c.width = cap; c.height = Math.round(band.image.height * cap / band.image.width); c.getContext('2d').drawImage(band.image, 0, 0, c.width, c.height); band.image = c; }
  for (const t of [band, lo]) { t.colorSpace = T.SRGBColorSpace; t.wrapS = T.RepeatWrapping; t.anisotropy = 4; }
  hdr.mapping = T.EquirectangularReflectionMapping; const pm = new T.PMREMGenerator(renderer), env = pm.fromEquirectangular(hdr); pm.dispose(); hdr.dispose();
  const u = { band: { value: band }, lo: { value: lo }, v0: { value: info.v0 }, v1: { value: info.v1 }, yaw: { value: yaw }, gain: { value: 1 }, tint: { value: new T.Vector3(1, 1, 1) }, sat: { value: 1 }, near: { value: 0 }, horizon: { value: new T.Vector4(1, 1, 1, 0) }, lift: { value: 0 }, soft: { value: 0 }, foc: { value: 3 } };
  const mat = new T.ShaderMaterial({
    uniforms: u, side: T.DoubleSide, depthWrite: true, toneMapped: false,
    vertexShader: 'varying vec3 vP; void main(){ vP = ( modelMatrix * vec4( position, 1. ) ).xyz; gl_Position = projectionMatrix * viewMatrix * vec4( vP, 1. ); }',
    fragmentShader: `varying vec3 vP; uniform sampler2D band, lo; uniform float v0, v1, yaw, gain, sat, soft, foc, lift; uniform vec3 tint; uniform vec4 horizon;
      vec3 inv( vec3 y ){ y = min( y, vec3( .955 ) ); vec3 a = 2.51 - 2.43*y, b = .03 - .59*y, c = -.14*y; return ( -b + sqrt( max( b*b - 4.*a*c, 0. ) ) ) / ( 2.*a ); }
      void main(){
        vec3 d = normalize( vP - vec3( 0., ${EYE.toFixed(2)}, 0. ) ); float az = atan( d.z, d.x ) - yaw; vec2 uv = vec2( az * .15915494 + .5, asin( clamp( d.y, -1., 1. ) ) * .31830989 + .5 );
        vec2 dx = dFdx( uv ), dy = dFdy( uv ); dx.x -= floor( dx.x + .5 ); dy.x -= floor( dy.x + .5 );
        float far = soft * smoothstep( foc * 1.15, foc * 3.2, distance( vP, cameraPosition ) ); vec2 ox = dx, oy = dy; dx *= 1. + 6. * far; dy *= 1. + 6. * far; // out of focus behind whoever is speaking
        float bv = ( uv.y - v0 ) / ( v1 - v0 ); vec2 k = vec2( 1., 1. / ( v1 - v0 ) );
        vec3 c = textureGrad( band, vec2( uv.x, clamp( bv, .002, .998 ) ), dx * k, dy * k ).rgb; if ( far > .02 ) { vec2 b = k * vec2( 1., 1. ); vec2 a1 = ( ox * 5. + oy * 2. ) * far, a2 = ( ox * -2. + oy * 5. ) * far; vec2 q = vec2( uv.x, bv ); a1.y *= k.y; a2.y *= k.y; c = c * .28 + .18 * ( textureGrad( band, clamp( q + a1, vec2( -9., .002 ), vec2( 9., .998 ) ), dx * k, dy * k ).rgb + textureGrad( band, clamp( q - a1, vec2( -9., .002 ), vec2( 9., .998 ) ), dx * k, dy * k ).rgb + textureGrad( band, clamp( q + a2, vec2( -9., .002 ), vec2( 9., .998 ) ), dx * k, dy * k ).rgb + textureGrad( band, clamp( q - a2, vec2( -9., .002 ), vec2( 9., .998 ) ), dx * k, dy * k ).rgb ); }
        vec3 l = textureGrad( lo, uv, dx, dy ).rgb;
        c = mix( l, c, smoothstep( 0., .05, bv ) * smoothstep( 1., .95, bv ) ); c = inv( c );
        float g = dot( c, vec3( .2126, .7152, .0722 ) ); c *= 1. + lift * ( 1. - smoothstep( 0., .22, g ) ); g = dot( c, vec3( .2126, .7152, .0722 ) ); c = mix( vec3( g ), c, sat ) * tint * gain;
        c = mix( c, horizon.rgb, horizon.a * smoothstep( .16, .0, abs( d.y ) ) );
        gl_FragColor = vec4( c, 1. );
      }`,
  });
  const g = new T.Group(), dome = new T.Mesh(new T.SphereGeometry(R, 48, 20, 0, Math.PI * 2, 0, Math.PI / 2), mat), disc = new T.Mesh(new T.CircleGeometry(R, 64).rotateX(-Math.PI / 2), mat); dome.name = 'dome'; disc.name = 'disc';
  dome.renderOrder = 2; disc.renderOrder = 1; // opaque people first, then the photo behind them
  const sh = new T.Mesh(new T.CircleGeometry(26, 40).rotateX(-Math.PI / 2), new T.ShadowMaterial({ color: 0x0a0c14, opacity: 0.62 })); sh.position.y = 0.004; sh.receiveShadow = true; sh.renderOrder = 3;
  g.add(dome, disc, sh);
  let sun = null; if (info.sun) { const s = new T.Vector3(...info.sun).applyAxisAngle(new T.Vector3(0, 1, 0), -yaw); sun = { dir: s, color: new T.Color(...info.color), power: info.power }; }
  return { group: g, dome, disc, shadow: sh, u, env: env.texture, yaw, sun, dispose() { band.dispose(); lo.dispose(); env.dispose(); mat.dispose(); dome.geometry.dispose(); disc.geometry.dispose(); sh.geometry.dispose(); sh.material.dispose(); g.removeFromParent(); } };
}
