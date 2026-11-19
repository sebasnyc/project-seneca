import * as THREE from 'three';

const finishes = {
  moonstone: {ivory: 0xf1e8da, gold: 0xcc9851, graphite: 0x333234, rim: 1, grain: .018, roughness: .27},
  porcelain: {ivory: 0xf3e9d8, gold: 0xd3a358, graphite: 0x373735, rim: .28, grain: .012, roughness: .24},
  relic: {ivory: 0xece0c7, gold: 0xb48242, graphite: 0x382f28, rim: .12, grain: .042, roughness: .42},
  sketch: {ivory: 0xf3e4cd, gold: 0xd2a454, graphite: 0x38332b, rim: .05, grain: .075, roughness: .72},
};

// Physically shaded meshes on the original rigid pivots. The pearlescent edge
// response is analytic and keeps the transparent overlay a single render pass.
export class MoonstoneStyle {
  constructor(finish='moonstone') {
    this.finish = finishes[finish] ?? finishes.moonstone;
    this.materials = new Map();
  }

  add(mesh) {
    const kneeRim = /^Knee_[LR]_Rim$/.test(mesh.name);
    mesh.material = Array.isArray(mesh.material)
      ? mesh.material.map(material => this.material(material.name))
      : this.material(kneeRim ? 'Satin antique gold' : mesh.material.name);
    if (mesh.name.startsWith('Sun_Ray_')) {
      for (const material of [mesh.material].flat()) material.side = THREE.DoubleSide;
    }
  }

  material(name) {
    if (this.materials.has(name)) return this.materials.get(name);
    const finish = this.finish;
    let material;
    if (/ivory|ceramic/i.test(name)) {
      material = new THREE.MeshPhysicalMaterial({
        color:finish.ivory, roughness:finish.roughness, metalness:.07,
        clearcoat:.6, clearcoatRoughness:.24, side:THREE.DoubleSide,
      });
      this.surface(material, 'pearl');
    } else if (/gold/i.test(name)) {
      material = new THREE.MeshPhysicalMaterial({
        color:finish.gold, metalness:.54, roughness:.26, clearcoat:.36,
      });
      this.surface(material,'gold');
    } else if (/amber optical glass/i.test(name)) {
      material = new THREE.MeshPhysicalMaterial({
        color:0xedab37, metalness:.06, roughness:.20, clearcoat:.76,
        clearcoatRoughness:.12, emissive:0xc18424, emissiveIntensity:.14,
      });
      this.surface(material,'iris');
    } else if (/reflection/i.test(name)) {
      material = new THREE.MeshBasicMaterial({color:0xfff7e5});
    } else {
      const color = /centres/i.test(name) ? 0x20110a
        : /barrels/i.test(name) ? 0x241d18 : /seams/i.test(name) ? 0x716758 : finish.graphite;
      material = new THREE.MeshStandardMaterial({color,metalness:.14,roughness:.48});
    }
    this.materials.set(name,material);
    return material;
  }

  surface(material,kind) {
    material.customProgramCacheKey = () => 'seneca-material-'+kind;
    material.onBeforeCompile = shader => {
      shader.uniforms.senecaRim = {value:this.finish.rim};
      shader.uniforms.senecaGrain = {value:this.finish.grain};
      shader.vertexShader = 'varying vec3 vSenecaLocal;\n'+shader.vertexShader
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvSenecaLocal = position;');
      shader.fragmentShader = 'varying vec3 vSenecaLocal;\nuniform float senecaRim;\nuniform float senecaGrain;\n'+shader.fragmentShader;
      const light = {
        pearl:`
          float edge = pow(1.0 - abs(normal.z), 2.25);
          float vein = sin(21.0 * vSenecaLocal.x + 14.0 * vSenecaLocal.y
            + 1.7 * sin(vSenecaLocal.y * 13.0 + vSenecaLocal.z * 8.0));
          float ribbon = pow(max(0.0, vein), 6.0);
          float colorShift = .5 + .5 * sin(normal.x * 5.0 + normal.y * 7.0);
          vec3 pearl = mix(vec3(.22,.31,.58), vec3(.65,.36,.13), colorShift);
          float grain = sin(vSenecaLocal.x * 258.0 + vSenecaLocal.y * 200.0);
          outgoingLight *= 1.0 + grain * senecaGrain;
          outgoingLight += pearl * edge * senecaRim * (.54 + .48 * ribbon);
          outgoingLight += vec3(.39,.23,.09) * pow(1.0-abs(normal.z), 8.0) * senecaRim;
        `,
        gold:`
          float reflection = .16 + .40 * smoothstep(.25,.85,normal.y);
          outgoingLight += vec3(.63,.36,.11) * reflection;
        `,
        iris:`
          float theta = atan(vSenecaLocal.y,vSenecaLocal.x);
          float fibers = sin(theta*78.0 + 2.2*sin(theta*23.0));
          float lensRadius = length(vSenecaLocal.xy);
          float ring = smoothstep(.50,.86,lensRadius) * (1.0-smoothstep(.88,1.0,lensRadius));
          outgoingLight *= .84 + .07 * fibers + .25 * ring;
          outgoingLight += vec3(.27,.12,.014) * clamp(lensRadius,0.0,1.0);
        `,
      }[kind];
      shader.fragmentShader = shader.fragmentShader.replace('#include <opaque_fragment>', light+'\n#include <opaque_fragment>');
    };
  }

  resize() {}

  dispose() {
    for (const material of this.materials.values()) material.dispose();
    this.materials.clear();
  }
}

export function lightSeneca(scene) {
  scene.add(new THREE.HemisphereLight(0xfff7ed,0x878090,1.45));
  for (const [position,color,power] of [
    [[-3,6,5],0xffede2,2.1],
    [[4,4,2],0xe1eeff,.65],
    [[0,5,-4],0xffdda3,1.55],
  ]) {
    const light = new THREE.DirectionalLight(color,power);
    light.position.set(...position);
    scene.add(light);
  }
}
