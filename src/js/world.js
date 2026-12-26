import * as THREE from "three";
import { loadPaintings } from "./assets.js";
import {
  HAND_IN,
  REACH_END,
  PINCH_TURN_START,
  PINCH_TURN_END,
  PULL_START,
  PULL_END,
  SNAP_AT,
  LIFT_START,
  LIFT_END,
  CLOSE_START,
  CLOSE_END,
  LOOK_START,
  LOOK_END,
  breathAmount,
  pickTargetZ,
  stopZ,
} from "./timeline.js";

export const WALK_START_Z = 0.55;
export const WALK_END_Z = -8.72;
export const EYE_HEIGHT = 1.52;

export function pathCenterX(z) {
  return 0.01 * Math.sin(z * 0.22);
}

function textureFromImage(image, repeat = 1) {
  const texture = new THREE.Texture(image);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 4;
  texture.premultiplyAlpha = false;
  texture.generateMipmaps = true;
  texture.minFilter = THREE.LinearMipmapLinearFilter;
  texture.magFilter = THREE.LinearFilter;
  if (repeat !== 1) {
    texture.wrapS = THREE.RepeatWrapping;
    texture.wrapT = THREE.RepeatWrapping;
    texture.repeat.set(repeat, repeat);
    texture.offset.set(0.31, 0.17);
  }
  texture.needsUpdate = true;
  return texture;
}

function paintedMaterial(map, { alphaTest = 0.04 } = {}) {
  return new THREE.MeshBasicMaterial({
    map,
    transparent: true,
    alphaTest,
    depthWrite: true,
    side: THREE.DoubleSide,
    toneMapped: false,
  });
}

function sprite(width, height, material) {
  return new THREE.Mesh(new THREE.PlaneGeometry(width, height), material);
}

function mulberry32(seed) {
  let a = seed >>> 0;
  return function rand() {
    a += 0x6d2b79f5;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function fitSprite(image, height) {
  const aspect = image.width / image.height;
  return { width: height * aspect, height };
}

function fitWidth(image, width) {
  const aspect = image.width / image.height;
  return { width, height: width / aspect };
}

function smoothstep(edge0, edge1, x) {
  const t = Math.min(1, Math.max(0, (x - edge0) / (edge1 - edge0)));
  return t * t * (3 - 2 * t);
}

export async function createWorld(scene, camera) {
  const rand = mulberry32(41);
  const paintings = await loadPaintings();

  const paperTex = textureFromImage(paintings.paper, 1);
  scene.background = paperTex;

  const groundTex = textureFromImage(paintings.ground, 4);
  const ground = new THREE.Mesh(
    new THREE.PlaneGeometry(56, 56),
    new THREE.MeshBasicMaterial({ map: groundTex, toneMapped: false })
  );
  ground.rotation.x = -Math.PI / 2;
  scene.add(ground);

  const mats = {
    treeA: paintedMaterial(textureFromImage(paintings.treeA), { alphaTest: 0.05 }),
    treeB: paintedMaterial(textureFromImage(paintings.treeB), { alphaTest: 0.05 }),
    treeC: paintedMaterial(textureFromImage(paintings.treeC), { alphaTest: 0.05 }),
    overhead: paintedMaterial(textureFromImage(paintings.overhead), { alphaTest: 0.035 }),
    bough: paintedMaterial(textureFromImage(paintings.bough), { alphaTest: 0.04 }),
    freesiaStem: paintedMaterial(textureFromImage(paintings.freesiaStem), { alphaTest: 0.03 }),
    freesiaStemB: paintedMaterial(textureFromImage(paintings.freesiaStemB), { alphaTest: 0.03 }),
    freesiaStemC: paintedMaterial(textureFromImage(paintings.freesiaStemC), { alphaTest: 0.03 }),
    freesiaClump: paintedMaterial(textureFromImage(paintings.freesiaClump), { alphaTest: 0.03 }),
    freesiaClumpB: paintedMaterial(textureFromImage(paintings.freesiaClumpB), { alphaTest: 0.03 }),
    freesiaDrift: paintedMaterial(textureFromImage(paintings.freesiaDrift), { alphaTest: 0.03 }),
    freesiaPicked: paintedMaterial(textureFromImage(paintings.freesiaPicked), { alphaTest: 0.03 }),
    freesiaBloom: paintedMaterial(textureFromImage(paintings.freesiaBloom), { alphaTest: 0.03 }),
    freesiaHeld: paintedMaterial(textureFromImage(paintings.freesiaHeld), { alphaTest: 0.03 }),
    freesiaStemFront: paintedMaterial(textureFromImage(paintings.freesiaStemFront), { alphaTest: 0.03 }),
    grass: paintings.grassTufts.map((image) =>
      paintedMaterial(textureFromImage(image), { alphaTest: 0.03 })
    ),
    fallen1: paintedMaterial(textureFromImage(paintings.fallenPear1), { alphaTest: 0.12 }),
    fallen2: paintedMaterial(textureFromImage(paintings.fallenPear2), { alphaTest: 0.12 }),
    fallen3: paintedMaterial(textureFromImage(paintings.fallenPear3), { alphaTest: 0.12 }),
    row: paintedMaterial(textureFromImage(paintings.row), { alphaTest: 0.04 }),
    handPick: paintedMaterial(textureFromImage(paintings.handPick), { alphaTest: 0.03 }),
    handHold: paintedMaterial(textureFromImage(paintings.handHold), { alphaTest: 0.03 }),
  };
  mats.handPick.depthTest = false;
  mats.handPick.depthWrite = false;
  mats.handPick.transparent = true;
  mats.handPick.opacity = 1;
  // Occlusion samples this map directly. Mipmaps blur the finger edge and
  // let a stray stem fleck survive on the thumb.
  mats.handPick.map.generateMipmaps = false;
  mats.handPick.map.minFilter = THREE.LinearFilter;
  mats.handPick.map.needsUpdate = true;
  // Late-summer gold on the painted plates, still cream-paper watercolour.
  const lateSummer = new THREE.Color(1.045, 0.968, 0.875);
  Object.values(mats).forEach((entry) => {
    const list = Array.isArray(entry) ? entry : [entry];
    list.forEach((material) => material.color.copy(lateSummer));
  });
  ground.material.color.setRGB(1.035, 0.962, 0.86);

  mats.handHold.depthTest = false;
  mats.handHold.depthWrite = false;
  mats.handHold.transparent = true;
  mats.handHold.opacity = 1;
  mats.freesiaHeld.depthTest = false;
  mats.freesiaHeld.depthWrite = false;
  mats.freesiaStemFront.depthTest = false;
  mats.freesiaStemFront.depthWrite = false;
  mats.freesiaStemFront.map.generateMipmaps = false;
  mats.freesiaStemFront.map.minFilter = THREE.LinearFilter;
  mats.freesiaStemFront.map.magFilter = THREE.LinearFilter;
  mats.freesiaStemFront.map.needsUpdate = true;
  mats.freesiaHeld.map.generateMipmaps = false;
  mats.freesiaHeld.map.minFilter = THREE.LinearFilter;
  mats.freesiaHeld.map.needsUpdate = true;

  // The stem stays visible in the finger gap and below the hand, but the
  // opaque fingers cover it so the pinch reads as a grip.
  const handOcclusion = {
    handMap: { value: mats.handPick.map },
    handInverse: { value: new THREE.Matrix4() },
    handSize: { value: new THREE.Vector2(1, 1) },
    handOcclude: { value: 0 },
    handOrigin: { value: new THREE.Vector3() },
    handNormal: { value: new THREE.Vector3(0, 0, 1) },
    cameraWorld: { value: new THREE.Vector3() },
  };
  const occludeBehindHand = (material) => {
    material.onBeforeCompile = (shader) => {
      shader.uniforms.handMap = handOcclusion.handMap;
      shader.uniforms.handInverse = handOcclusion.handInverse;
      shader.uniforms.handSize = handOcclusion.handSize;
      shader.uniforms.handOcclude = handOcclusion.handOcclude;
      shader.uniforms.handOrigin = handOcclusion.handOrigin;
      shader.uniforms.handNormal = handOcclusion.handNormal;
      shader.uniforms.cameraWorld = handOcclusion.cameraWorld;
      shader.vertexShader = shader.vertexShader
        .replace("#include <common>", "#include <common>\nvarying vec3 vHandWorld;")
        .replace(
          "#include <begin_vertex>",
          "#include <begin_vertex>\nvHandWorld = (modelMatrix * vec4(transformed, 1.0)).xyz;"
        );
      shader.fragmentShader = shader.fragmentShader
        .replace(
          "#include <common>",
          `#include <common>
varying vec3 vHandWorld;
uniform sampler2D handMap;
uniform mat4 handInverse;
uniform vec2 handSize;
uniform float handOcclude;
uniform vec3 handOrigin;
uniform vec3 handNormal;
uniform vec3 cameraWorld;`
        )
        .replace(
          "#include <alphatest_fragment>",
          `if (handOcclude > 0.5) {
            // The stem sits nearer the lens than the hand. Project along the
            // camera ray so a stem pixel is hidden only where it covers the hand.
            vec3 viewRay = vHandWorld - cameraWorld;
            float denom = dot(viewRay, handNormal);
            vec3 hit = vHandWorld;
            if (abs(denom) > 0.00001) {
              float along = dot(handOrigin - cameraWorld, handNormal) / denom;
              hit = cameraWorld + viewRay * along;
            }
            vec4 handPoint = handInverse * vec4(hit, 1.0);
            vec2 handUv = handPoint.xy / handSize + 0.5;
            if (handUv.x > 0.0 && handUv.x < 1.0 && handUv.y > 0.0 && handUv.y < 1.0) {
              float handA = texture2D(handMap, handUv, 0.0).a;
              if (handA > 0.18) discard;
            }
          }
          #include <alphatest_fragment>`
        );
    };
    material.customProgramCacheKey = () => "hand-occlude-v5";
    material.needsUpdate = true;
  };
  occludeBehindHand(mats.freesiaStemFront);
  // The held stem is thin. Occluding it against the hand hid the grip, so the
  // short stem stays drawn over the pinch and sticks out below the fingers.
  mats.freesiaHeld.depthTest = false;

  // Orchard pear trees stand about 3.4 m. Fruit stays small against that height.
  const treeSizes = {
    a: fitSprite(paintings.treeA, 3.42),
    b: fitSprite(paintings.treeB, 3.28),
    c: fitSprite(paintings.treeC, 3.36),
  };
  const overheadSize = fitSprite(paintings.overhead, 1.72);
  const boughSize = fitSprite(paintings.bough, 0.92);
  const stemSize = fitSprite(paintings.freesiaStem, 0.46);
  const stemBSize = fitSprite(paintings.freesiaStemB, 0.44);
  const stemCSize = fitSprite(paintings.freesiaStemC, 0.45);
  const clumpSize = fitSprite(paintings.freesiaClump, 0.5);
  const clumpBSize = fitSprite(paintings.freesiaClumpB, 0.48);
  // Wide painted drifts sit low and overlap, so the floor reads as one bed
  // instead of separate stems with pale gaps between them.
  const driftSize = fitSprite(paintings.freesiaDrift, 0.3);
  const pickedSize = fitSprite(paintings.freesiaPicked, 0.5);
  const bloomSize = fitSprite(
    paintings.freesiaBloom,
    0.5 * (paintings.freesiaBloom.height / paintings.freesiaPicked.height)
  );
  const grassSizes = paintings.grassTufts.map((image) => fitSprite(image, 0.24));
  const fallenSizes = [
    fitWidth(paintings.fallenPear1, 0.112),
    fitWidth(paintings.fallenPear2, 0.108),
    fitWidth(paintings.fallenPear3, 0.116),
  ];
  const rowSize = fitSprite(paintings.row, 2.35);
  // The arm plate is taller than the painted hand. Keep the hand at the
  // approved size by scaling from the original 1072px hand height.
  const handScale = 0.52 / 1072;
  const pickSize = {
    width: paintings.handPick.width * handScale,
    height: paintings.handPick.height * handScale,
  };
  const holdSize = fitSprite(paintings.handHold, 0.52);

  const orchard = new THREE.Group();
  scene.add(orchard);
  const billboards = [];
  const groundPlants = [];
  const fallenPlates = [];

  function markBillboard(mesh) {
    billboards.push(mesh);
    return mesh;
  }

  function addPlate(material, size, x, y, z, scale = 1, tilt = 0, flip = false) {
    const mesh = sprite(size.width * scale, size.height * scale, material);
    mesh.position.set(x, y, z);
    mesh.userData.tilt = tilt;
    mesh.userData.flip = flip;
    orchard.add(mesh);
    return markBillboard(mesh);
  }

  function addFallenPear(kind, x, z, scale = 1, yaw = 0) {
    const size = fallenSizes[kind % 3];
    const material = [mats.fallen1, mats.fallen2, mats.fallen3][kind % 3];
    const mesh = sprite(size.width * scale, size.height * scale, material);
    mesh.rotation.x = -Math.PI / 2;
    mesh.rotation.z = yaw;
    mesh.position.set(x, 0.012, z);
    mesh.visible = false;
    orchard.add(mesh);
    fallenPlates.push(mesh);
    return mesh;
  }

  // Prefer the trees whose fruit stays small; tree B is used more sparingly.
  const treeKinds = [
    ["a", mats.treeA],
    ["c", mats.treeC],
    ["a", mats.treeA],
    ["b", mats.treeB],
    ["c", mats.treeC],
  ];

  function addTree(kindIndex, x, z, scale, flip) {
    const [kind, material] = treeKinds[kindIndex % treeKinds.length];
    const size = treeSizes[kind];
    addPlate(material, size, x, (size.height * scale) / 2, z, scale, (rand() - 0.5) * 0.012, flip);
  }

  // Dense garden: trunks close on both sides from the first step, with a
  // second row behind so the walk stays among whole leafy pear trees.
  const treeBases = [];
  for (let i = 0; i < 12; i += 1) {
    const z = 1.15 - i * 1.68;
    const leftX = -1.92 - (i % 2) * 0.07;
    const rightX = 1.98 + ((i + 1) % 2) * 0.06;
    addTree(i, leftX, z, 0.98 + rand() * 0.04, i % 2 === 1);
    addTree(i + 2, rightX, z - 0.82, 0.97 + rand() * 0.04, i % 2 === 0);
    treeBases.push([leftX, z], [rightX, z - 0.82]);
    if (i % 2 === 0) {
      addTree(i + 1, -3.55 - (i % 3) * 0.08, z - 0.4, 0.92 + rand() * 0.05, true);
      addTree(i + 3, 3.62 + (i % 3) * 0.07, z - 1.1, 0.93 + rand() * 0.05, false);
    }
  }

  addPlate(mats.row, rowSize, 0.02, rowSize.height * 0.4, -18.4, 1.85, 0, false);

  // High fruiting canopy only further down the aisle, never as a near curtain
  // across the opening frame.
  for (let i = 0; i < 8; i += 1) {
    const z = -3.4 - i * 0.72;
    const side = i % 2 === 0 ? -1 : 1;
    addPlate(
      mats.overhead,
      overheadSize,
      side * (1.22 + (i % 3) * 0.1),
      2.82 - (i % 3) * 0.02,
      z,
      0.58 - i * 0.008,
      side * 0.01,
      i % 2 === 1
    );
  }
  addPlate(mats.bough, boughSize, -0.92, 2.52, -4.6, 0.52, 0.01, false);
  addPlate(mats.bough, boughSize, 0.96, 2.48, -6.1, 0.5, -0.01, true);

  function addGroundPlant(material, size, x, z, scale, tilt, flip) {
    const group = new THREE.Group();
    group.position.set(x, 0, z);
    const mesh = sprite(size.width * scale, size.height * scale, material);
    mesh.position.set(0, (size.height * scale) / 2, 0);
    if (flip) mesh.scale.x = -1;
    // A clump that is only partly past the frame must keep drawing until the
    // last painted pixel leaves, the same way a pear tree stays visible.
    mesh.frustumCulled = false;
    group.add(mesh);
    group.userData.tilt = tilt;
    group.userData.height = size.height * scale;
    group.userData.halfWidth = (size.width * scale) / 2;
    orchard.add(group);
    groundPlants.push(group);
    return { group, mesh };
  }

  function addFreesia(kind, x, z, scale, flip) {
    const table = {
      a: [mats.freesiaStem, stemSize],
      b: [mats.freesiaStemB, stemBSize],
      c: [mats.freesiaStemC, stemCSize],
    };
    const [material, size] = table[kind] || table.a;
    return addGroundPlant(material, size, x, z, scale, (rand() - 0.5) * 0.03, flip);
  }

  function addGrass(x, z, scale, flip) {
    const index = Math.floor(rand() * mats.grass.length);
    const size = grassSizes[index];
    addGroundPlant(mats.grass[index], size, x, z, scale, (rand() - 0.5) * 0.05, flip);
  }

  function addClump(kind, x, z, scale, flip) {
    if (kind === "drift") {
      return addGroundPlant(mats.freesiaDrift, driftSize, x, z, scale, (rand() - 0.5) * 0.02, flip);
    }
    const material = kind === "b" ? mats.freesiaClumpB : mats.freesiaClump;
    const size = kind === "b" ? clumpBSize : clumpSize;
    return addGroundPlant(material, size, x, z, scale, (rand() - 0.5) * 0.025, flip);
  }

  const pickTarget = { x: 0.04, z: pickTargetZ() };
  const pickShift = pickTarget.z - -5.68;
  function nearPickTarget(x, z) {
    return Math.hypot(x - pickTarget.x, z - pickTarget.z) < 0.34;
  }

  for (let i = 0; i < 520; i += 1) {
    const z = 1.6 - rand() * 13.8;
    const x = (rand() - 0.5) * 7.0;
    addGrass(x, z, 0.78 + rand() * 0.85, rand() > 0.5);
  }

  // Loose freesia clumps among the grass, including a denser bed along the path
  // so the look-down lands in flowers.
  for (let i = 0; i < 150; i += 1) {
    const z = 0.95 - rand() * 11.2;
    let x = (rand() - 0.5) * 5.2;
    if (Math.abs(x) < 0.18 && rand() < 0.28) {
      x += x < 0 ? -0.28 : 0.28;
    }
    if (nearPickTarget(x, z)) continue;
    const roll = rand();
    const kind = roll < 0.34 ? "a" : roll < 0.67 ? "b" : "c";
    const scale = 0.86 + rand() * 0.28;
    addFreesia(kind, x, z, scale, rand() > 0.5);
    addGrass(x + (rand() - 0.5) * 0.48, z + (rand() - 0.5) * 0.34, 0.78 + rand() * 0.36, rand() > 0.5);
  }

  // A continuous bed under the walking line so the fingers pass through stems
  // and blooms rather than over bare grass.
  for (let i = 0; i < 62; i += 1) {
    const z = 0.7 - i * 0.18;
    const x = ((i % 5) - 2) * 0.15 + (rand() - 0.5) * 0.08;
    if (!nearPickTarget(x, z)) {
      addFreesia(i % 2 === 0 ? "a" : "b", x, z, 0.9 + (i % 3) * 0.04, i % 2 === 1);
    }
    addGrass(x + 0.18, z - 0.08, 0.8, i % 2 === 0);
  }

  const nearClumps = [
    [-0.72, 0.18, "a", 0.96, true],
    [0.78, -0.22, "b", 0.94, false],
    [-0.58, -0.7, "b", 1.0, false],
    [0.64, -1.15, "a", 0.98, true],
    [-0.82, -1.7, "a", 0.96, true],
    [0.7, -2.2, "b", 0.94, false],
    [-0.6, -2.75, "a", 0.92, true],
    [0.88, -3.25, "b", 0.96, false],
    [-0.74, -3.85, "a", 0.94, false],
    [0.66, -4.4, "b", 0.9, true],
    [-0.5, -5.05, "a", 0.92, true],
    [0.58, -5.6, "b", 0.9, false],
  ];
  nearClumps.forEach(([x, z, kind, scale, flip]) => {
    if (nearPickTarget(x, z)) return;
    addFreesia(kind, x, z, scale, flip);
    addGrass(x + 0.22, z - 0.12, 0.98, !flip);
  });

  // Cover the whole floor, from the foreground to the horizon. Spacing opens
  // with distance so the field stays lush nearby and thins naturally far away.
  function fieldSpacing(z) {
    const dist = Math.max(0, WALK_START_Z - z);
    if (dist < 6) return 0.34;
    if (dist < 12) return 0.58;
    if (dist < 18) return 0.8;
    return 1.08;
  }
  function fieldHalfWidth(z) {
    const dist = Math.max(0, WALK_START_Z - z);
    if (dist < 6) return 5.0;
    if (dist < 12) return 6.8;
    if (dist < 18) return 9.0;
    return 11.6;
  }
  let fieldZ = 1.5;
  while (fieldZ > -26.8) {
    const spacing = fieldSpacing(fieldZ);
    const half = fieldHalfWidth(fieldZ);
    const cols = Math.ceil((half * 2) / spacing);
    for (let c = 0; c <= cols; c += 1) {
      const x = -half + c * spacing + (rand() - 0.5) * spacing * 1.15;
      const z = fieldZ + (rand() - 0.5) * spacing * 1.05;
      if (x < -half - 0.2 || x > half + 0.2) continue;
      if (nearPickTarget(x, z)) continue;
      const roll = rand();
      const kind = roll < 0.34 ? "a" : roll < 0.67 ? "b" : "c";
      const scale = 0.86 + rand() * 0.24;
      addFreesia(kind, x, z, scale, rand() > 0.5);
      addGrass(
        x + (rand() - 0.5) * 0.42,
        z + (rand() - 0.5) * 0.34,
        0.72 + rand() * 0.38,
        rand() > 0.5
      );
      if (rand() > 0.35) {
        addGrass(
          x + (rand() - 0.5) * spacing,
          z + (rand() - 0.5) * spacing,
          0.62 + rand() * 0.3,
          rand() > 0.5
        );
      }
    }
    fieldZ -= spacing * (0.72 + rand() * 0.28);
  }

  // Overlapping clumps and low drifts across the floor the camera walks
  // through. Single stems leave pale gaps; these wider paintings close them
  // so the ground reads as one continuous field.
  for (let i = 0; i < 780; i += 1) {
    const z = 1.7 - rand() * 12.6;
    const x = (rand() - 0.5) * 5.6;
    if (nearPickTarget(x, z)) continue;
    const roll = rand();
    if (roll < 0.46) {
      addClump("drift", x, z, 0.86 + rand() * 0.34, rand() > 0.5);
    } else {
      addClump(roll < 0.73 ? "a" : "b", x, z, 0.82 + rand() * 0.28, rand() > 0.5);
    }
    addGrass(x + (rand() - 0.5) * 0.36, z + (rand() - 0.5) * 0.22, 0.7 + rand() * 0.36, rand() > 0.5);
  }

  // Fill the walking corridor so pale lanes do not open between clumps,
  // including the stretch the camera sees as it slows and looks down.
  for (let i = 0; i < 1100; i += 1) {
    const z = 1.45 - rand() * 12.0;
    const x = (rand() - 0.5) * 4.2;
    if (nearPickTarget(x, z)) continue;
    if (rand() < 0.5) {
      addFreesia(rand() < 0.5 ? "a" : "b", x, z, 0.8 + rand() * 0.22, rand() > 0.5);
    }
    addGrass(x + (rand() - 0.5) * 0.2, z + (rand() - 0.5) * 0.16, 0.7 + rand() * 0.34, rand() > 0.5);
    addGrass(x + (rand() - 0.5) * 0.28, z + (rand() - 0.5) * 0.2, 0.58 + rand() * 0.28, rand() > 0.5);
  }

  treeBases.forEach(([x, z], index) => {
    const towardPath = x < 0 ? 0.52 : -0.52;
    addFreesia(index % 2 === 0 ? "b" : "a", x + towardPath, z + 0.18, 0.84 + (index % 3) * 0.05, x > 0);
    addGrass(x + towardPath * 0.4, z - 0.16, 0.95, index % 2 === 0);
    addGrass(x + towardPath * 0.75, z + 0.14, 0.82, index % 2 === 1);
    addFallenPear(index, x + towardPath * 0.62, z + 0.02, 0.96, (rand() - 0.5) * 1.6);
    if (index % 2 === 0) {
      addFallenPear(index + 1, x + towardPath * 0.95, z - 0.14, 0.9, (rand() - 0.5) * 1.4);
    }
  });

  const endFruit = [
    [-0.1, -8.92, 0, 1.08, 0.4],
    [0.14, -9.02, 1, 1.04, -0.7],
    [-0.28, -9.12, 2, 1.1, 1.1],
    [0.02, -9.2, 0, 1.02, -0.2],
    [0.26, -9.08, 1, 1.06, 0.8],
    [-0.04, -9.32, 2, 1.08, -1.0],
    [-0.36, -9.24, 1, 1.0, 0.3],
    [0.2, -9.4, 0, 1.04, 1.3],
    [-0.02, -8.98, 2, 0.98, -0.5],
    [0.38, -9.28, 2, 1.0, 0.6],
    [-0.18, -9.48, 0, 0.96, 0.9],
    [0.08, -9.54, 1, 0.98, -1.2],
  ];
  endFruit.forEach(([x, z, kind, scale, yaw]) => addFallenPear(kind, x, z, scale, yaw));

  addFreesia("a", -0.52, -9.08, 0.96, true);
  addFreesia("b", 0.56, -9.16, 0.94, false);
  addFreesia("a", -0.24, -9.46, 0.9, false);
  addFreesia("b", 0.36, -9.52, 0.94, true);
  addFreesia("a", -0.74, -9.34, 0.88, false);
  addFreesia("a", 0.78, -9.4, 0.92, true);
  addFreesia("b", 0.06, -9.68, 0.86, true);
  addFreesia("a", -0.58, -9.62, 0.84, false);

  // The look-down and pick see only a short patch of ground. Overlap clumps
  // through that patch so the floor reads as one continuous field, with no
  // bare square gaps between plants.
  const lookBedZ = stopZ();
  for (let i = 0; i < 520; i += 1) {
    const x = -1.95 + rand() * 3.9;
    const z = lookBedZ + 0.32 - rand() * 1.95;
    if (nearPickTarget(x, z)) continue;
    const kind = rand() < 0.5 ? "a" : "b";
    addFreesia(kind, x, z, 0.84 + rand() * 0.18, rand() > 0.5);
    if (rand() < 0.55) {
      addClump(rand() < 0.5 ? "drift" : kind, x + (rand() - 0.5) * 0.16, z + (rand() - 0.5) * 0.12, 0.78 + rand() * 0.22, rand() > 0.5);
    }
    addGrass(x + (rand() - 0.5) * 0.2, z + (rand() - 0.5) * 0.16, 0.76 + rand() * 0.3, rand() > 0.5);
    if (rand() > 0.28) {
      addGrass(x + (rand() - 0.5) * 0.24, z + (rand() - 0.5) * 0.18, 0.64 + rand() * 0.26, rand() > 0.5);
    }
  }

  // The squat ends on one upright freesia. The open flower stays on this stem
  // until the pinch snaps it free, and the bare stem remains after the pick.
  // Stem and picked plates share the same 560x1017 crop, so the swap stays registered.
  const targetPlant = addGroundPlant(
    mats.freesiaStem,
    pickedSize,
    pickTarget.x,
    pickTarget.z,
    1.04,
    0,
    false
  );
  addFreesia("b", -0.28, -5.58 + pickShift, 0.92, true);
  addFreesia("a", 0.34, -5.52 + pickShift, 0.9, false);

  const bloom = sprite(bloomSize.width * 1.04, bloomSize.height * 1.04, mats.freesiaBloom);
  bloom.renderOrder = 8;
  bloom.frustumCulled = false;
  bloom.visible = false;
  scene.add(bloom);

  const plantMesh = targetPlant.mesh;
  const plantW = pickedSize.width * 1.04;
  const plantH = pickedSize.height * 1.04;
  // The pull moves this plant toward the camera. Keep the planted spot so
  // that offset is reapplied from rest instead of accumulating every frame.
  const plantRest = targetPlant.group.position.clone();
  // Bloom crop sits on the open flower of the upright stem plate.
  const bloomCenterU = (326 + paintings.freesiaBloom.width / 2) / paintings.freesiaPicked.width;
  const bloomCenterV = 1 - (188 + paintings.freesiaBloom.height / 2) / paintings.freesiaPicked.height;
  const bloomAnchor = new THREE.Object3D();
  bloomAnchor.position.set((bloomCenterU - 0.5) * plantW, (bloomCenterV - 0.5) * plantH, 0.006);
  plantMesh.add(bloomAnchor);
  // The open bloom and its stem stay in front of the hand until the snap,
  // so the fingers close on a stem that is still attached to the plant.
  const stemFront = sprite(plantW, plantH, mats.freesiaStemFront);
  // Draw the gripped stem over the fingers so the pinch stays visible.
  stemFront.renderOrder = 15;
  stemFront.frustumCulled = false;
  stemFront.position.z = 0.001;
  plantMesh.add(stemFront);

  const stemLocal = new THREE.Vector3(
    (27.5 / paintings.freesiaBloom.width - 0.5) * bloom.geometry.parameters.width,
    (1 - 271 / paintings.freesiaBloom.height - 0.5) * bloom.geometry.parameters.height,
    0
  );
  // Grass around the picked stem, and across the ground between the camera
  // and that stem, so the close shot does not open a bare patch in the bed.
  for (let i = 0; i < 28; i += 1) {
    const ang = (i / 28) * Math.PI * 2 + 0.2;
    const rad = 0.13 + (i % 4) * 0.045;
    addGrass(
      pickTarget.x + Math.cos(ang) * rad,
      pickTarget.z + Math.sin(ang) * rad * 0.72,
      0.7 + (i % 3) * 0.05,
      i % 2 === 0
    );
  }
  for (let i = 0; i < 90; i += 1) {
    const x = pickTarget.x - 0.85 + rand() * 1.7;
    const z = pickTarget.z + 0.06 + rand() * 0.5;
    if (Math.hypot(x - pickTarget.x, z - pickTarget.z) < 0.11) continue;
    addGrass(x, z, 0.68 + rand() * 0.32, rand() > 0.5);
  }
  addGrass(0.22, -5.7 + pickShift, 0.92, false);
  addGrass(-0.3, -9.06, 0.92, false);
  addGrass(0.36, -9.14, 0.88, true);
  addGrass(-0.08, -9.32, 0.86, false);
  addGrass(0.18, -9.5, 0.84, true);
  addGrass(-0.66, -9.28, 0.9, false);
  addGrass(0.6, -9.58, 0.84, true);

  // Looking down, the nearest ground sits only a short step in front of the
  // camera. Space complete clumps closely through that band so a root that
  // stays inside the bottom edge can sit near it, instead of a bare strip.
  for (let i = 0; i < 460; i += 1) {
    const x = -1.75 + rand() * 3.5;
    const z = pickTarget.z + 0.52 - rand() * 1.4;
    if (nearPickTarget(x, z)) continue;
    addFreesia(rand() < 0.5 ? "a" : "b", x, z, 0.78 + rand() * 0.16, rand() > 0.5);
    if (rand() < 0.62) {
      addClump(rand() < 0.45 ? "drift" : "b", x + (rand() - 0.5) * 0.14, z + (rand() - 0.5) * 0.1, 0.74 + rand() * 0.2, rand() > 0.5);
    }
    addGrass(x + (rand() - 0.5) * 0.16, z + (rand() - 0.5) * 0.12, 0.7 + rand() * 0.28, rand() > 0.5);
    if (rand() > 0.4) {
      addGrass(x + (rand() - 0.5) * 0.2, z + (rand() - 0.5) * 0.14, 0.6 + rand() * 0.22, rand() > 0.5);
    }
  }

  const pick = sprite(pickSize.width, pickSize.height, mats.handPick);
  pick.renderOrder = 12;
  pick.frustumCulled = false;
  pick.visible = false;
  camera.add(pick);

  // Held crop is the open bloom and a short stem, cut from the same plate.
  const heldH = plantH * (paintings.freesiaHeld.height / 1017);
  const heldW = heldH * (paintings.freesiaHeld.width / paintings.freesiaHeld.height);
  const held = sprite(heldW, heldH, mats.freesiaHeld);
  // The held stem has to stay visible in the pinch and stick out below the fingers.
  held.renderOrder = 13;
  held.frustumCulled = false;
  held.visible = false;
  camera.add(held);
  const heldPinchLocal = new THREE.Vector3(
    (50 / paintings.freesiaHeld.width - 0.5) * heldW,
    (1 - 244 / paintings.freesiaHeld.height - 0.5) * heldH,
    0
  );
  const heldBloomLocal = new THREE.Vector3(
    (128 / paintings.freesiaHeld.width - 0.5) * heldW,
    (1 - 112 / paintings.freesiaHeld.height - 0.5) * heldH,
    0
  );

  // Pinch stays on the same painted fingers. The arm plate is padded on the
  // left and continued below the old cut, so the pixel is shifted by that pad.
  const pinchLocal = new THREE.Vector3(
    (1322 / paintings.handPick.width - 0.5) * pickSize.width,
    (1 - 284 / paintings.handPick.height - 0.5) * pickSize.height,
    0
  );
  const handRot = new THREE.Euler(-0.06, 0.02, -0.18);
  const tmpWorld = new THREE.Vector3();
  const plantQuat = new THREE.Quaternion();
  const uprightQuat = new THREE.Quaternion();
  const faceQuat = new THREE.Quaternion();
  const faceMatrix = new THREE.Matrix4();
  const plantCenter = new THREE.Vector3();
  const toCamera = new THREE.Vector3();
  const axisX = new THREE.Vector3();
  const axisY = new THREE.Vector3();
  const axisZ = new THREE.Vector3();
  const screenUp = new THREE.Vector3();
  const worldUp = new THREE.Vector3(0, 1, 0);
  const camForward = new THREE.Vector3();

  function quaternionFacing(group, camera, stemUp, out) {
    // Face the camera, and keep the painted stem running toward the top of
    // the frame. A card that only tips toward a downward camera lies flat,
    // and the stem then reads as a sideways fan.
    plantCenter.set(group.position.x, (group.userData.height || 0.4) * 0.45, group.position.z);
    toCamera.copy(camera.position).sub(plantCenter);
    if (toCamera.lengthSq() < 1e-6) toCamera.set(0, 0, 1);
    axisZ.copy(toCamera).normalize();
    axisY.copy(stemUp);
    axisY.addScaledVector(axisZ, -axisY.dot(axisZ));
    if (axisY.lengthSq() < 1e-5) {
      axisY.copy(worldUp).addScaledVector(axisZ, -worldUp.dot(axisZ));
    }
    if (axisY.lengthSq() < 1e-5) axisY.set(0, 0, 1);
    axisY.normalize();
    axisX.crossVectors(axisY, axisZ).normalize();
    axisY.crossVectors(axisZ, axisX).normalize();
    faceMatrix.makeBasis(axisX, axisY, axisZ);
    out.setFromRotationMatrix(faceMatrix);
  }

  function placePinch(targetLocal) {
    pick.rotation.copy(handRot);
    const rotated = pinchLocal.clone().multiply(pick.scale).applyEuler(pick.rotation);
    pick.position.copy(targetLocal).sub(rotated);
  }

  function pinchOnRay(worldPoint, cam, depth) {
    const ndc = worldPoint.clone().project(cam);
    const rayPoint = new THREE.Vector3(ndc.x, ndc.y, 0.5).unproject(cam);
    cam.worldToLocal(rayPoint);
    return rayPoint.multiplyScalar(depth / rayPoint.z);
  }

  function update(time, progress, viewCamera) {
    const cam = viewCamera || camera;
    if (!cam) return;
    cam.updateMatrixWorld(true);
    scene.updateMatrixWorld(true);

    fallenPlates.forEach((mesh) => {
      mesh.visible = Math.abs(mesh.position.z - cam.position.z) < 6.5;
    });
    billboards.forEach((mesh) => {
      if (!mesh.visible) return;
      mesh.lookAt(cam.position.x, mesh.position.y, cam.position.z);
      if (mesh.userData.tilt) mesh.rotateZ(mesh.userData.tilt);
      if (mesh.userData.flip) mesh.scale.x = -Math.abs(mesh.scale.x || 1);
    });

    // A vertical card foreshortens into a sideways fan when the camera looks
    // down. Turn each ground plant to face the camera, keeping the painted
    // stem upright, so the strap leaves stay taller than they are wide.
    const lookDown = smoothstep(LOOK_START - 0.15, LOOK_END, progress);
    targetPlant.group.position.copy(plantRest);
    plantMesh.position.y = plantH / 2;
    screenUp.set(0, 1, 0).applyQuaternion(cam.quaternion);
    cam.getWorldDirection(camForward);
    groundPlants.forEach((group) => {
      // Stay drawn until the whole clump is behind the lens. A world-Z test
      // hid plants that were still in frame once the camera looked down, and
      // a frame-edge test made clumps vanish instead of sliding out.
      const height = group.userData.height || 0.4;
      const halfWidth = group.userData.halfWidth || 0.2;
      plantCenter.set(group.position.x, height * 0.5, group.position.z);
      const depth = plantCenter.sub(cam.position).dot(camForward);
      group.visible = depth > -(height + halfWidth) - 0.2;
      if (!group.visible) return;
      quaternionFacing(group, cam, worldUp, uprightQuat);
      quaternionFacing(group, cam, screenUp, faceQuat);
      group.quaternion.copy(uprightQuat).slerp(faceQuat, lookDown);
      if (group.userData.tilt) group.rotateZ(group.userData.tilt);
    });
    scene.updateMatrixWorld(true);

    // Reach, pinch, pull, snap, hold, then bring the flower close to the lens.
    const reach = smoothstep(HAND_IN, REACH_END, progress);
    const pinchTurn = smoothstep(PINCH_TURN_START, PINCH_TURN_END, progress);
    const pull = smoothstep(PULL_START, PULL_END, progress);
    const snapped = progress >= SNAP_AT;
    // After the snap the hand holds still for a beat so the cut stem can
    // spring back and the break reads, then the flower lifts aside.
    const lift = smoothstep(LIFT_START, LIFT_END, progress);
    const close = smoothstep(CLOSE_START, CLOSE_END, progress);
    const baseQuat = targetPlant.group.quaternion.clone();
    const basePos = plantRest;
    const plantBaseY = plantH / 2;
    const applyBend = (amount) => {
      targetPlant.group.quaternion.copy(baseQuat);
      targetPlant.group.position.copy(basePos);
      plantMesh.position.y = plantBaseY;
      if (amount > 0) {
        // Draw the stem taut: the bloom rises and comes toward the camera.
        targetPlant.group.rotateZ(-0.24 * amount);
        plantMesh.position.y = plantBaseY + 0.07 * amount;
        targetPlant.group.position.z = basePos.z + 0.07 * amount;
      }
      scene.updateMatrixWorld(true);
    };
    const platePointWorld = (px, py, out) => {
      const local = new THREE.Vector3(
        (px / 560 - 0.5) * plantW,
        (1 - py / 1017 - 0.5) * plantH,
        0
      );
      out.copy(local);
      return plantMesh.localToWorld(out);
    };
    const pinchFromPlant = () => {
      // Stem pixels just under the open bloom on the 560x1017 plate.
      platePointWorld(352, 432, tmpWorld);
      return pinchOnRay(tmpWorld, cam, -0.5);
    };

    // Measure the pulled stem, then leave the plant bent only while the hand
    // is still drawing the stem taut. After the snap the stem springs back.
    applyBend(1);
    const snapPinch = pinchFromPlant();
    platePointWorld(430, 300, tmpWorld);
    const snapBloom = pinchOnRay(tmpWorld, cam, -0.5);
    const snapMatch = snapBloom.distanceTo(snapPinch) / Math.max(heldBloomLocal.distanceTo(heldPinchLocal), 1e-4);
    // The pull leaves the stem taut. At the snap the cut stem springs back
    // on the same frame, so the break is visible instead of easing open later.
    const bend = snapped ? 0 : pull;
    applyBend(bend);
    if (snapped) {
      // Drop the cut stem so its top sits clearly below the short stem in the fingers.
      plantMesh.position.y = plantBaseY - 0.062;
      targetPlant.group.position.z = basePos.z - 0.024;
      scene.updateMatrixWorld(true);
    }

    pick.visible = progress >= HAND_IN;
    pick.material = mats.handPick;
    plantMesh.material = snapped ? mats.freesiaPicked : mats.freesiaStem;
    // Until the snap, the stem stays in front of the fingers so the pinch
    // and the pull read on the plant. After the snap the held flower carries it.
    stemFront.visible = progress >= HAND_IN && !snapped;
    plantMesh.material.color.set(0xffffff);
    stemFront.material.color.set(0xffffff);
    // Pinch the stem just below the open bloom. The flower stays on the plant
    // until the snap, then the same grip holds the short snapped stem.
    const handDepth = THREE.MathUtils.lerp(-0.5, -0.32, close);
    const plantPinch = pinchFromPlant();
    const startPinch = new THREE.Vector3(-0.02, -0.7, -0.5);
    // The snap lifts the picked stem clear of the plant, then the hand
    // carries it aside so the cut stem and the missing bloom both read.
    // Lift and shift the picked stem off the plant stem so the break reads
    // in the full frame, not only in a close crop.
    const freedPinch = snapPinch.clone().add(new THREE.Vector3(-0.085, 0.034, 0.05));
    const liftedPinch = snapPinch.clone().add(new THREE.Vector3(
      -0.085 - 0.12 * lift,
      0.034 + 0.006 * lift,
      0.05 + 0.02 * lift
    ));
    const breath = progress >= CLOSE_END ? breathAmount(progress) : 0;
    // Hand and held flower share this pinch, so the inhale lifts them together.
    // The rise is small, and the wrist turns a little with it, so the hold
    // reads as a breath rather than a plate sliding in the frame.
    const breathTurn = 0.014 * breath;
    const closePinch = new THREE.Vector3(
      0.01 - 0.0011 * breath,
      -0.055 + 0.0056 * breath,
      handDepth + 0.0022 * breath
    );
    const pinchTarget = plantPinch.clone();
    if (progress < REACH_END) pinchTarget.copy(startPinch).lerp(plantPinch, reach);
    else if (!snapped) pinchTarget.copy(plantPinch);
    else if (lift <= 0) pinchTarget.copy(freedPinch);
    else if (close <= 0) pinchTarget.copy(liftedPinch);
    else pinchTarget.copy(liftedPinch).lerp(closePinch, close);
    // Keep the hand small enough at the pinch that the stem and leaves
    // stay visible around it, then grow as the flower comes close.
    const handScale = 1.02 + 0.04 * lift + 0.16 * close;
    pick.scale.setScalar(handScale);
    // Enter from the bottom, then turn so the palm clears the stem being picked.
    const holdTurn = THREE.MathUtils.lerp(-0.18, -0.64, pinchTurn);
    handRot.z = THREE.MathUtils.lerp(holdTurn, -0.22, close) + breathTurn;
    placePinch(pinchTarget);
    pick.updateMatrixWorld(true);

    held.visible = snapped;
    if (snapped) {
      // Match the plant bloom at the snap, then grow as the hand brings it close.
      // The held stem turns with the wrist on the breath so the grip stays put.
      const heldScale = snapMatch * THREE.MathUtils.lerp(1, 1.04, lift) * THREE.MathUtils.lerp(1, 1.82, close);
      held.rotation.set(0, 0, breathTurn);
      const heldOffset = heldPinchLocal.clone().multiplyScalar(heldScale).applyEuler(held.rotation);
      held.position.copy(pinchTarget).sub(heldOffset);
      held.scale.setScalar(heldScale);
    }

    pick.updateMatrixWorld(true);
    handOcclusion.handInverse.value.copy(pick.matrixWorld).invert();
    handOcclusion.handOrigin.value.setFromMatrixPosition(pick.matrixWorld);
    handOcclusion.handNormal.value.set(0, 0, 1).transformDirection(pick.matrixWorld);
    cam.getWorldPosition(handOcclusion.cameraWorld.value);
    // matrixWorld already includes the hand scale, so the inverse lands in
    // the unscaled sprite space.
    handOcclusion.handSize.value.set(pickSize.width, pickSize.height);
    handOcclusion.handOcclude.value = pick.visible ? 1 : 0;

    bloom.visible = false;
    bloom.userData.onTop = false;
  }

  function drawPickBloom() {
    // The picked flower is held in the hand plate after the snap.
  }

  return { update, drawPickBloom };
}
