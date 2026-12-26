import * as THREE from "three";
import { loadPaintings } from "./assets.js";
import {
  HAND_IN,
  REACH_END,
  FINGER_CLOSE_START,
  FINGER_CLOSE_END,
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

function upperStemTexture(image, cutY, fade) {
  // During the pinch the lower stem stays behind the hand. Only the bloom
  // and the short stem above the grip stay in front, so the stem cannot
  // cross the thumb or the wrist.
  const canvas = document.createElement("canvas");
  canvas.width = image.width;
  canvas.height = image.height;
  const ctx = canvas.getContext("2d");
  ctx.drawImage(image, 0, 0);
  const pixels = ctx.getImageData(0, 0, canvas.width, canvas.height);
  for (let y = cutY; y < canvas.height; y += 1) {
    const keep = y < cutY + fade ? 1 - (y - cutY) / fade : 0;
    for (let x = 0; x < canvas.width; x += 1) {
      pixels.data[(y * canvas.width + x) * 4 + 3] *= keep;
    }
  }
  ctx.putImageData(pixels, 0, 0);
  return canvas;
}

function canvasTexture(canvas) {
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 8;
  texture.premultiplyAlpha = false;
  texture.generateMipmaps = false;
  texture.minFilter = THREE.LinearFilter;
  texture.magFilter = THREE.LinearFilter;
  texture.needsUpdate = true;
  return texture;
}

function textureFromImage(image, repeat = 1) {
  const texture = new THREE.Texture(image);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 8;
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

  // A finer repeat keeps the painted blades readable on the walk without
  // turning the look-down into large dark scratches.
  const groundTex = textureFromImage(paintings.ground, 5.6);
  // Keep the short blades readable up close. The far lawn can soften.
  groundTex.generateMipmaps = true;
  groundTex.minFilter = THREE.LinearMipmapLinearFilter;
  groundTex.magFilter = THREE.LinearFilter;
  groundTex.anisotropy = 8;
  groundTex.needsUpdate = true;
  const groundMat = new THREE.MeshBasicMaterial({ map: groundTex, toneMapped: false });
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(56, 56), groundMat);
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
    freesiaStemGrip: paintedMaterial(canvasTexture(upperStemTexture(paintings.freesiaStemFront, 468, 28)), { alphaTest: 0.03 }),
    freesiaWildSingles: paintings.freesiaWildSingles.map((image) =>
      paintedMaterial(textureFromImage(image), { alphaTest: 0.03 })
    ),
    freesiaWildPairs: paintings.freesiaWildPairs.map((image) =>
      paintedMaterial(textureFromImage(image), { alphaTest: 0.03 })
    ),
    freesiaWildGroups: paintings.freesiaWildGroups.map((image) =>
      paintedMaterial(textureFromImage(image), { alphaTest: 0.03 })
    ),
    grass: paintings.grassTufts.map((image) => {
      const material = paintedMaterial(textureFromImage(image), { alphaTest: 0.03 });
      // Tufts sit in the lawn, so they take the same green as the short grass.
      material.color.setRGB(0.96, 0.98, 0.86);
      return material;
    }),
    fallen1: paintedMaterial(textureFromImage(paintings.fallenPear1), { alphaTest: 0.12 }),
    fallen2: paintedMaterial(textureFromImage(paintings.fallenPear2), { alphaTest: 0.12 }),
    fallen3: paintedMaterial(textureFromImage(paintings.fallenPear3), { alphaTest: 0.12 }),
    row: paintedMaterial(textureFromImage(paintings.row), { alphaTest: 0.04 }),
    handPick: paintedMaterial(textureFromImage(paintings.handPick), { alphaTest: 0.02 }),
    handPickOpen: paintedMaterial(textureFromImage(paintings.handPickOpen), { alphaTest: 0.02 }),
    handPickHalf: paintedMaterial(textureFromImage(paintings.handPickHalf), { alphaTest: 0.02 }),
    handPickThumb: paintedMaterial(textureFromImage(paintings.handPickThumb), { alphaTest: 0.02 }),
    handHold: paintedMaterial(textureFromImage(paintings.handHold), { alphaTest: 0.03 }),
  };
  [mats.handPick, mats.handPickOpen, mats.handPickHalf, mats.handPickThumb].forEach((material) => {
    material.depthTest = false;
    material.depthWrite = false;
    material.transparent = true;
    material.opacity = 1;
    // Finger edges stay sharp so the stem can sit cleanly behind the open
    // fingers and in front of the thumb without a soft halo.
    material.map.generateMipmaps = false;
    material.map.minFilter = THREE.LinearFilter;
    material.map.needsUpdate = true;
  });
  // Late-summer gold on the painted plates, still cream-paper watercolour.
  const lateSummer = new THREE.Color(1.045, 0.968, 0.875);
  Object.values(mats).forEach((entry) => {
    const list = Array.isArray(entry) ? entry : [entry];
    list.forEach((material) => material.color.copy(lateSummer));
  });
  // Keep the short lawn the yellow-olive of the approved mockup.
  ground.material.color.setRGB(1.0, 1.0, 0.98);
  // Tint after the late-summer grade so the short tufts sit in the lawn.
  mats.grass.forEach((material) => material.color.setRGB(0.98, 0.98, 0.78));
  // Wild freesias stay the cool white of the approved mockup. Mipmaps were
  // averaging the small petals into pale dots once the bunches receded.
  [...mats.freesiaWildSingles, ...mats.freesiaWildPairs, ...mats.freesiaWildGroups].forEach((material) => {
    material.color.setRGB(0.98, 0.975, 0.94);
    material.alphaTest = 0.012;
    material.map.generateMipmaps = false;
    material.map.minFilter = THREE.LinearFilter;
    material.map.magFilter = THREE.LinearFilter;
    material.map.needsUpdate = true;
  });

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
  mats.freesiaStemGrip.depthTest = false;
  mats.freesiaStemGrip.depthWrite = false;
  mats.freesiaStemGrip.map.generateMipmaps = false;
  mats.freesiaStemGrip.map.minFilter = THREE.LinearFilter;
  mats.freesiaStemGrip.map.magFilter = THREE.LinearFilter;
  mats.freesiaStemGrip.map.needsUpdate = true;
  mats.freesiaHeld.map.generateMipmaps = false;
  mats.freesiaHeld.map.minFilter = THREE.LinearFilter;
  mats.freesiaHeld.map.needsUpdate = true;

  // Finger depth is a fixed draw order, not a per-pixel discard. The open
  // fingers stay behind the stem on every frame, and the thumb plate stays
  // in front once the pinch closes.
  mats.freesiaHeld.depthTest = false;

  // Orchard pear trees stand about 3.4 m. Fruit stays small against that height.
  const treeSizes = {
    a: fitSprite(paintings.treeA, 3.42),
    b: fitSprite(paintings.treeB, 3.28),
    c: fitSprite(paintings.treeC, 3.36),
  };
  const overheadSize = fitSprite(paintings.overhead, 1.72);
  const boughSize = fitSprite(paintings.bough, 0.92);
  // Small wild freesia bunches sized to the approved mockup. Singles, pairs,
  // and small groups stay readable as painted clusters, with the blooms
  // sitting low in the grass instead of collapsing into white marks.
  const wildSingleSizes = paintings.freesiaWildSingles.map((image) => fitSprite(image, 0.206));
  const wildPairSizes = paintings.freesiaWildPairs.map((image) => fitSprite(image, 0.198));
  const wildGroupSizes = paintings.freesiaWildGroups.map((image) => {
    const byHeight = fitSprite(image, 0.190);
    // Wide sprays stay small bunches instead of spreading into a large clump.
    if (byHeight.width <= 0.248) return byHeight;
    return fitWidth(image, 0.248);
  });
  // The picked stem stays a little taller than the field so the pinch still reads.
  const pickedSize = fitSprite(paintings.freesiaPicked, 0.42);
  const bloomSize = fitSprite(
    paintings.freesiaBloom,
    0.42 * (paintings.freesiaBloom.height / paintings.freesiaPicked.height)
  );
  // Short lawn grass. Blades stay low across the open ground, and stand only
  // a little taller beside the freesias, the way the approved mockup paints them.
  const grassSizes = paintings.grassTufts.map((image) => fitSprite(image, 0.108));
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
    group.userData.grass = false;
    orchard.add(group);
    groundPlants.push(group);
    return { group, mesh };
  }

  function addWildBunch(kind, x, z, scale, flip) {
    const table = {
      single: [mats.freesiaWildSingles, wildSingleSizes],
      pair: [mats.freesiaWildPairs, wildPairSizes],
      group: [mats.freesiaWildGroups, wildGroupSizes],
    };
    const [materials, sizes] = table[kind] || table.single;
    const index = Math.floor(rand() * materials.length);
    return addGroundPlant(materials[index], sizes[index], x, z, scale, (rand() - 0.5) * 0.04, flip);
  }

  function addGrass(x, z, scale, flip) {
    const index = Math.floor(rand() * mats.grass.length);
    const size = grassSizes[index];
    const planted = addGroundPlant(mats.grass[index], size, x, z, scale, (rand() - 0.5) * 0.05, flip);
    planted.group.userData.grass = true;
    return planted;
  }

  const pickTarget = { x: 0.04, z: pickTargetZ() };
  const pickShift = pickTarget.z - -5.68;
  function nearPickTarget(x, z) {
    return Math.hypot(x - pickTarget.x, z - pickTarget.z) < 0.34;
  }

  // Short lawn across the whole floor. Standing tufts carry the blade look of
  // the approved mockup; grass beside the wild freesias stands only a little taller.
  function fieldHalfWidth(z) {
    const dist = Math.max(0, WALK_START_Z - z);
    if (dist < 6) return 5.2;
    if (dist < 12) return 7.0;
    if (dist < 18) return 9.2;
    return 11.8;
  }

  const bunchCenters = [];
  const bunchGrid = new Map();
  const GRID = 0.7;
  function gridKey(ix, iz) {
    return ix + "," + iz;
  }
  function rememberBunch(x, z) {
    bunchCenters.push({ x, z });
    const ix = Math.floor(x / GRID);
    const iz = Math.floor(z / GRID);
    const key = gridKey(ix, iz);
    const bucket = bunchGrid.get(key);
    if (bucket) bucket.push({ x, z });
    else bunchGrid.set(key, [{ x, z }]);
  }
  function bunchGap(z) {
    const dist = Math.max(0, WALK_START_Z - z);
    // Open grass between small bunches, matching the approved mockup. Near
    // flowers stay separated; the far lawn stays speckled to the horizon.
    const base = dist < 7 ? 0.74 : dist < 12 ? 0.82 : dist < 17 ? 0.92 : dist < 22 ? 1.04 : 1.16;
    return base * (0.62 + rand() * 0.78);
  }
  function patchOpen(x, z) {
    // Two slow waves keep the scatter uneven, with open grass between patches.
    const wave = Math.sin(x * 0.73 + z * 0.41) * Math.cos(x * 0.29 - z * 0.58);
    const drift = Math.sin(x * 0.19 - z * 0.27 + 1.4);
    return wave * 0.72 + drift * 0.28;
  }
  function clearOfBunches(x, z, gap) {
    const reach = Math.ceil(gap / GRID) + 1;
    const ix = Math.floor(x / GRID);
    const iz = Math.floor(z / GRID);
    for (let dz = -reach; dz <= reach; dz += 1) {
      for (let dx = -reach; dx <= reach; dx += 1) {
        const bucket = bunchGrid.get(gridKey(ix + dx, iz + dz));
        if (!bucket) continue;
        for (let i = 0; i < bucket.length; i += 1) {
          const other = bucket[i];
          if (Math.hypot(other.x - x, other.z - z) < gap) return false;
        }
      }
    }
    return true;
  }

  function placeWildBunch(x, z) {
    rememberBunch(x, z);
    const roll = rand();
    // Small bunches dominate, with singles and pairs mixed in, like the mockup.
    const kind = roll < 0.22 ? "single" : roll < 0.60 ? "pair" : "group";
    const scale = (kind === "group" ? 0.84 : 0.88) + rand() * (kind === "group" ? 0.16 : 0.22);
    addWildBunch(kind, x, z, scale, rand() > 0.5);
    // Grass stands taller only where the freesias grow. The open lawn stays short.
    addGrass(x + (rand() - 0.5) * 0.03, z + 0.006 + rand() * 0.012, 1.28 + rand() * 0.16, rand() > 0.5);
    if (rand() > 0.16) {
      addGrass(x + (rand() - 0.5) * 0.055, z - 0.006 + (rand() - 0.5) * 0.018, 1.12 + rand() * 0.12, rand() > 0.5);
    }
    if (rand() > 0.62) {
      addGrass(x + (rand() - 0.5) * 0.07, z + (rand() - 0.5) * 0.02, 1.02 + rand() * 0.1, rand() > 0.5);
    }
    // A nearby companion keeps the scatter uneven without growing a large clump.
    if (rand() > 0.94) {
      const ox = (rand() - 0.5) * 0.38;
      const oz = (rand() - 0.5) * 0.28;
      if (!nearPickTarget(x + ox, z + oz) && clearOfBunches(x + ox, z + oz, 0.22)) {
        rememberBunch(x + ox, z + oz);
        addWildBunch(rand() > 0.5 ? "single" : "pair", x + ox, z + oz, 0.72 + rand() * 0.18, rand() > 0.5);
        addGrass(x + ox, z + oz + 0.01, 1.12 + rand() * 0.08, rand() > 0.5);
      }
    }
  }

  // Random scatter from ahead of the opening camera through the horizon.
  // The nearest strip stays short grass so bunches do not crowd the bottom edge.
  let attempts = 0;
  while (attempts < 220000) {
    attempts += 1;
    const z = 0.28 - rand() * 27.6;
    const half = fieldHalfWidth(z);
    const x = (rand() - 0.5) * half * 2;
    if (nearPickTarget(x, z)) continue;
    const dist = Math.max(0, WALK_START_Z - z);
    if (dist < 8 && patchOpen(x, z) < -0.34 && rand() > 0.62) continue;
    if (dist >= 8 && dist < 14 && patchOpen(x, z) < -0.22 && rand() > 0.42) continue;
    if (dist >= 14 && dist < 20 && patchOpen(x, z) < -0.16 && rand() > 0.38) continue;
    if (dist >= 20 && patchOpen(x, z) < -0.10 && rand() > 0.40) continue;
    if (!clearOfBunches(x, z, bunchGap(z))) continue;
    placeWildBunch(x, z);
  }

  // Fill any leftover bare patch so the lawn stays continuous without
  // settling into rows. These sit in the gaps the first scatter missed.
  for (let i = 0; i < 280; i += 1) {
    const z = 0.18 - rand() * 27.4;
    const half = fieldHalfWidth(z);
    const x = (rand() - 0.5) * half * 2;
    if (nearPickTarget(x, z)) continue;
    const dist = Math.max(0, WALK_START_Z - z);
    // A light second pass closes bare gaps, including the far lawn, without packing it.
    if (dist < 8 && rand() > 0.08) continue;
    if (dist >= 8 && dist < 14 && rand() > 0.12) continue;
    if (dist >= 14 && rand() > 0.16) continue;
    if (patchOpen(x, z) < -0.02 && rand() > 0.42) continue;
    const gap = bunchGap(z) * (dist > 12 ? 1.06 : 1.08);
    if (!clearOfBunches(x, z, gap)) continue;
    placeWildBunch(x, z);
  }

  // A few short blades across the open lawn. The painted ground carries the
  // continuous grass; these stay sparse so the lawn does not break into clumps.
  // The look-down keeps these cards upright, so the short blades foreshorten.
  const tuftGrid = new Map();
  const TUFT_GRID = 0.42;
  function tuftKey(ix, iz) {
    return ix + "," + iz;
  }
  function clearOfTufts(x, z, gap) {
    const reach = Math.ceil(gap / TUFT_GRID) + 1;
    const ix = Math.floor(x / TUFT_GRID);
    const iz = Math.floor(z / TUFT_GRID);
    for (let dz = -reach; dz <= reach; dz += 1) {
      for (let dx = -reach; dx <= reach; dx += 1) {
        const bucket = tuftGrid.get(tuftKey(ix + dx, iz + dz));
        if (!bucket) continue;
        for (let i = 0; i < bucket.length; i += 1) {
          if (Math.hypot(bucket[i].x - x, bucket[i].z - z) < gap) return false;
        }
      }
    }
    return true;
  }
  function rememberTuft(x, z) {
    const key = tuftKey(Math.floor(x / TUFT_GRID), Math.floor(z / TUFT_GRID));
    const bucket = tuftGrid.get(key);
    if (bucket) bucket.push({ x, z });
    else tuftGrid.set(key, [{ x, z }]);
  }
  // Open lawn stays the short painted ground. Standing blades belong only
  // beside the freesia bunches, the way the approved mockup paints them.

  treeBases.forEach(([x, z], index) => {
    const towardPath = x < 0 ? 0.52 : -0.52;
    addGrass(x + towardPath * 0.4, z - 0.16, 1.05, index % 2 === 0);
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
  addWildBunch("pair", -0.28, -5.58 + pickShift, 0.96, true);
  addWildBunch("single", 0.34, -5.52 + pickShift, 0.94, false);
  addGrass(-0.28, -5.58 + pickShift, 1.06, false);
  addGrass(0.34, -5.52 + pickShift, 1.04, true);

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
  // The stem stays in front of the open fingers on every frame.
  stemFront.renderOrder = 14;
  stemFront.layers.set(2);
  stemFront.frustumCulled = false;
  stemFront.position.z = 0.001;
  plantMesh.add(stemFront);

  const stemLocal = new THREE.Vector3(
    (27.5 / paintings.freesiaBloom.width - 0.5) * bloom.geometry.parameters.width,
    (1 - 271 / paintings.freesiaBloom.height - 0.5) * bloom.geometry.parameters.height,
    0
  );
  // Grass stands a little taller around the picked stem. The rest of the
  // look-down stays the same short lawn and small bunches as the walk.
  for (let i = 0; i < 3; i += 1) {
    const ang = (i / 3) * Math.PI * 2 + 0.4;
    addGrass(
      pickTarget.x + Math.cos(ang) * 0.09,
      pickTarget.z + Math.sin(ang) * 0.07,
      1.06,
      i % 2 === 0
    );
  }

  const pickOpen = sprite(pickSize.width, pickSize.height, mats.handPickOpen);
  const pickHalf = sprite(pickSize.width, pickSize.height, mats.handPickHalf);
  const pick = sprite(pickSize.width, pickSize.height, mats.handPick);
  const pickThumb = sprite(pickSize.width, pickSize.height, mats.handPickThumb);
  // Back fingers stay behind the stem. The thumb plate is the only hand
  // layer drawn in front of the stem, and only once the pinch closes.
  [pickOpen, pickHalf, pick].forEach((mesh, index) => {
    // Later poses draw over the earlier ones while the fingers close.
    mesh.renderOrder = 11 + index;
    // Back fingers draw in their own pass, before the stem.
    mesh.layers.set(1);
    mesh.frustumCulled = false;
    mesh.visible = false;
    camera.add(mesh);
  });
  pickThumb.renderOrder = 16;
  // The thumb draws after the stem, so the pinch stays in front on every frame.
  pickThumb.layers.set(3);
  pickThumb.frustumCulled = false;
  pickThumb.visible = false;
  camera.add(pickThumb);

  // Held crop is the open bloom and a short stem, cut from the same plate.
  const heldH = plantH * (paintings.freesiaHeld.height / 1017);
  const heldW = heldH * (paintings.freesiaHeld.width / paintings.freesiaHeld.height);
  const held = sprite(heldW, heldH, mats.freesiaHeld);
  // The held stem sits in front of the back fingers. The thumb covers the grip.
  held.renderOrder = 14;
  held.layers.set(2);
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
  function gripLocal(image, px, py) {
    return new THREE.Vector3(
      (px / image.width - 0.5) * pickSize.width,
      (1 - py / image.height - 0.5) * pickSize.height,
      0
    );
  }
  // Open and half grips sit in the gap between the fingers and the thumb,
  // so the stem passes through that opening and does not cross the thumb.
  const openGripLocal = gripLocal(paintings.handPickOpen, 1468, 292);
  const halfGripLocal = gripLocal(paintings.handPickHalf, 1414, 254);
  // Closed pinch sits in the contact between thumb and index, so a short
  // stem stays visible in the grip while the thumb covers the stem.
  const pinchLocal = gripLocal(paintings.handPick, 1348, 284);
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

  function placeGrip(mesh, grip, targetLocal) {
    mesh.rotation.copy(handRot);
    const rotated = grip.clone().multiply(mesh.scale).applyEuler(mesh.rotation);
    mesh.position.copy(targetLocal).sub(rotated);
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
      // Grass stays upright so a look-down foreshortens the short blades.
      // Turning those cards toward the camera made the lawn read as long strokes.
      const face = group.userData.grass ? 0 : lookDown;
      group.quaternion.copy(uprightQuat).slerp(faceQuat, face);
      if (group.userData.tilt) group.rotateZ(group.userData.tilt);
      // The painted mockup keeps mid and far bunches readable as little
      // clusters. A mild distance scale stops them collapsing into white dots.
      if (!group.userData.grass) {
        const ahead = Math.max(0, cam.position.z - group.position.z);
        const boost = ahead <= 3.4 ? 1 : Math.min(1.34, 1 + (ahead - 3.4) * 0.03);
        group.scale.setScalar(boost);
      } else {
        group.scale.setScalar(1);
      }
    });
    scene.updateMatrixWorld(true);

    // Reach, pinch, pull, snap, hold, then bring the flower close to the lens.
    const reach = smoothstep(HAND_IN, REACH_END, progress);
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

    const handShown = progress >= HAND_IN;
    plantMesh.material = snapped ? mats.freesiaPicked : mats.freesiaStem;
    // Until the snap, the stem stays in front of the fingers so the pinch
    // and the pull read on the plant. After the snap the held flower carries it.
    stemFront.visible = progress >= HAND_IN && !snapped;
    plantMesh.material.color.set(0xffffff);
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
    const handScaleNow = handScale;
    [pickOpen, pickHalf, pick, pickThumb].forEach((mesh) => mesh.scale.setScalar(handScaleNow));
    // Fingers stay open through the reach and go behind the stem, then close
    // from open to half to pinch. Each painted pose stays fully opaque, so the
    // lawn never shows through and the finger edges do not ghost.
    const fingerClose = snapped ? 1 : smoothstep(FINGER_CLOSE_START, FINGER_CLOSE_END, progress);
    const pose = !handShown ? "none" : fingerClose < 0.34 ? "open" : fingerClose < 0.68 ? "half" : "pinch";
    // Open fingers stay behind the whole stem. Once the fingers close, only
    // the bloom and the stem above the grip stay in front of the hand.
    stemFront.material = pose === "open" || pose === "none" ? mats.freesiaStemFront : mats.freesiaStemGrip;
    stemFront.material.color.set(0xffffff);
    // Open and half poses turn so the thumb stays beside the stem. The closed
    // pinch turns the other way and brings the thumb plate in front.
    const poseTurn = pose === "open" ? 0.20 : pose === "half" ? 0.08 : -0.12;
    handRot.z = THREE.MathUtils.lerp(poseTurn, -0.1, close) + breathTurn;
    const openWeight = pose === "open" ? 1 : 0;
    const halfWeight = pose === "half" ? 1 : 0;
    const pinchWeight = pose === "pinch" ? 1 : 0;
    // The thumb plate matches the closed pinch. It stays in front of the stem
    // once the pinch closes, and stays in front through the lift.
    const thumbWeight = pinchWeight;
    placeGrip(pickOpen, openGripLocal, pinchTarget);
    placeGrip(pickHalf, halfGripLocal, pinchTarget);
    placeGrip(pick, pinchLocal, pinchTarget);
    placeGrip(pickThumb, pinchLocal, pinchTarget);
    pickOpen.visible = openWeight > 0.02;
    pickHalf.visible = halfWeight > 0.02;
    pick.visible = pinchWeight > 0.02;
    pickThumb.visible = thumbWeight > 0.02;
    mats.handPickOpen.opacity = openWeight;
    mats.handPickHalf.opacity = halfWeight;
    mats.handPick.opacity = pinchWeight;
    mats.handPickThumb.opacity = thumbWeight;
    pickOpen.updateMatrixWorld(true);
    pickHalf.updateMatrixWorld(true);
    pick.updateMatrixWorld(true);
    pickThumb.updateMatrixWorld(true);
    if (typeof window !== "undefined") {
      const stemWorld = new THREE.Vector3();
      platePointWorld(352, 432, stemWorld);
      const gripWorld = pinchTarget.clone();
      cam.localToWorld(gripWorld);
      const toScreen = (v) => {
        const p = v.clone().project(cam);
        return [((p.x + 1) / 2) * 1280, ((1 - p.y) / 2) * 720];
      };
      window.__pickDebug = {
        t: progress,
        pose,
        stem: toScreen(stemWorld).map((n) => +n.toFixed(1)),
        grip: toScreen(gripWorld).map((n) => +n.toFixed(1)),
        rotZ: +handRot.z.toFixed(3),
      };
    }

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

    bloom.visible = false;
    bloom.userData.onTop = false;
  }

  function drawPickBloom(renderer, viewCamera) {
    // Draw order alone was not enough: the stem kept landing on top of the
    // thumb. Separate passes keep the back fingers behind the stem and the
    // thumb in front of it on every frame.
    if (!renderer || !viewCamera) return;
    const cam = viewCamera;
    const background = scene.background;
    const autoClear = renderer.autoClear;
    scene.background = null;
    renderer.autoClear = false;
    const pass = (layer) => {
      cam.layers.set(layer);
      renderer.clearDepth();
      renderer.render(scene, cam);
    };
    pass(1);
    pass(2);
    pass(3);
    cam.layers.set(0);
    scene.background = background;
    renderer.autoClear = autoClear;
  }

  return { update, drawPickBloom };
}
