import * as T from './vendor/three.module.min.js';

const clamp = value => Math.min(1, Math.max(0, value));
const ease = value => {
    const t = clamp(value);
    return t * t * (3 - 2 * t);
};
const time = (value, start, end) => ease((value - start) / (end - start));
const lerp = T.MathUtils.lerp;
const sand = [0xb99870, 0xa58360, 0xc4a17a, 0xa17e5c];
const greens = [0x56663e, 0x4c6038, 0x667743, 0x374d35, 0x7d8555];
const unitBox = new T.BoxGeometry();
const rock = new T.IcosahedronGeometry(1, 1);
const crown = new T.IcosahedronGeometry(1, 2);
const stem = new T.CylinderGeometry(.56, 1, 1, 6);
const sphere = new T.SphereGeometry(1, 12, 8);

function randomGenerator(seed) {
    return () => {
        seed = (1664525 * seed + 1013904223) >>> 0;
        return seed / 4294967296;
    };
}

function surfaceTexture(kind) {
    const canvas = document.createElement('canvas');
    canvas.width = 256;
    canvas.height = 256;
    const ctx = canvas.getContext('2d');
    const random = randomGenerator(42);
    const image = ctx.createImageData(256, 256);
    for (let y = 0; y < 256; y++) {
        for (let x = 0; x < 256; x++) {
            const ripple = Math.sin(x * .095 + Math.cos(y * .028) * 3) * Math.sin(y * .19);
            const waterBands = Math.max(0, Math.sin(y * .29 + Math.sin(x * .041) * .9)) ** 5;
            const grain = kind === 'water'
                ? 194 + ripple * 13 + waterBands * 42
                : 231 + ripple * 5 + (random() - .5) * 30;
            const at = (y * 256 + x) * 4;
            image.data[at] = grain;
            image.data[at + 1] = grain;
            image.data[at + 2] = grain;
            image.data[at + 3] = 255;
        }
    }
    ctx.putImageData(image, 0, 0);
    if (kind === 'paving') {
        ctx.lineWidth = 1;
        ctx.strokeStyle = 'rgba(49,37,20,.36)';
        for (let row = 0; row < 8; row++) {
            ctx.beginPath();
            ctx.moveTo(0, row * 32 + .5);
            ctx.lineTo(256, row * 32 + .5);
            for (let col = 0; col < 9; col++) {
                const x = col * 32 + 16 * (row % 2) + .5;
                ctx.moveTo(x, row * 32);
                ctx.lineTo(x, (row + 1) * 32);
            }
            ctx.stroke();
        }
    }
    const texture = new T.CanvasTexture(canvas);
    texture.wrapS = texture.wrapT = T.RepeatWrapping;
    texture.anisotropy = 4;
    texture.colorSpace = T.SRGBColorSpace;
    return texture;
}

function solid(color, map, roughness = .84) {
    return new T.MeshStandardMaterial({ color, map, roughness });
}

function put(parent, geometry, material, x, y, z, w, h, d, angle = 0) {
    const mesh = new T.Mesh(geometry, material);
    mesh.position.set(x, y, z);
    mesh.scale.set(w, h, d);
    mesh.rotation.y = angle;
    parent.add(mesh);
    return mesh;
}

function box(parent, material, x, y, z, w, h, d, angle = 0) {
    return put(parent, unitBox, material, x, y, z, w, h, d, angle);
}

// Keep each moving course as its own group and instance its repeated materials within it.
function instance(group) {
    group.updateMatrixWorld(true);
    const entries = new Map();
    for (const mesh of group.children) {
        const key = mesh.geometry.uuid + mesh.material.uuid;
        if (!entries.has(key)) entries.set(key, []);
        entries.get(key).push(mesh);
    }
    group.clear();
    for (const [first, ...rest] of entries.values()) {
        const pieces = [first, ...rest];
        const batch = new T.InstancedMesh(first.geometry, first.material, pieces.length);
        pieces.forEach((mesh, index) => batch.setMatrixAt(index, mesh.matrix));
        batch.castShadow = true;
        batch.receiveShadow = true;
        group.add(batch);
    }
}

function buildTerrain(scene, materials) {
    const base = new T.Group();
    box(base, materials.soilEdge, 0, -1.05, 0, 19.5, 1.85, 26);
    box(base, materials.soilBand, 0, -.61, 0, 19.57, .16, 26.07);
    box(base, materials.soilBand, 0, -1.48, 0, 19.56, .12, 26.06);
    box(base, materials.soilTop, 0, -.14, 0, 19.69, .36, 26.14);
    const terrain = new T.PlaneGeometry(19.4, 25.85, 48, 64).rotateX(-Math.PI / 2);
    const point = terrain.attributes.position;
    const colors = [];
    const color = new T.Color();
    const soilTrack = new T.Color(0x9a855f);
    for (let i = 0; i < point.count; i++) {
        const x = point.getX(i);
        const z = point.getZ(i);
        const bank = ease((Math.abs(x) - 1.65) / 3.7);
        const grade = ease((10 - z) / 22);
        const wave = Math.cos(z * .65 + x * .48) * Math.sin(x * .7 - z * .4);
        const detail = Math.sin(x * 3.4 - z * 2.8) * Math.cos(x * 1.6 + z * 3.2);
        const path = 1 - ease((Math.abs(x) - 1.2) / 1.45);
        point.setY(i, .05 + bank * (grade * .78 + .13 + wave * .18) + wave * .048 + detail * .027);
        color.setHex(0x827052).lerp(soilTrack, path * .7);
        color.multiplyScalar(.97 + wave * .09 + detail * .048);
        colors.push(color.r, color.g, color.b);
    }
    terrain.setAttribute('color', new T.Float32BufferAttribute(colors, 3));
    terrain.computeVertexNormals();
    const top = new T.Mesh(terrain, new T.MeshStandardMaterial({
        vertexColors: true, map: materials.grain, roughness: 1
    }));
    top.receiveShadow = true;
    for (const z of [-9.8, -3.25, 3.35, 10.25]) {
        for (const side of [-1, 1]) {
            const y = z < 0 ? .53 : .36;
            box(base, materials.bark, side * 2.2, y, z, .075, .64, .078);
            box(base, materials.lip, side * 2.2, y + .285, z, .108, .09, .108);
        }
    }
    instance(base);
    base.add(top);
    scene.add(base);
}

function terrace(scene, tiers, materials) {
    const wallPositions = [];
    for (let index = 0; index < tiers.length; index++) {
        const { y, z, length, width } = tiers[index];
        const group = new T.Group();
        for (const side of [-1, 1]) {
            const x = 5.45 * side;
            box(group, materials.sand[1], x, (y - .3) / 2, z, 7.2, y + .3, length + .05);
            box(group, materials.paving, x, y + .035, z, 7.2, .16, length + .05);
            const edge = (width / 2 + .12) * side;
            box(group, materials.lip, edge, y + .17, z, .27, .21, length + .05);
            const outside = 8.85 * side;
            box(group, materials.sand[1], outside, y + .25, z, .48, .58, length);
            box(group, materials.lip, outside, y + .55, z, .62, .12, length + .07);
            for (let joint = 0; joint < 12; joint++) {
                const jointZ = z - length / 2 + .25 + joint * length / 12;
                box(group, materials.sand[joint % 4], outside, y + .25, jointZ, .5, .53, length / 12 - .024);
            }
            for (let plantIndex = 0; plantIndex < 2; plantIndex++) {
                const planterZ = z + (plantIndex === 0 ? -1.55 : 1.48);
                const planterX = (plantIndex === 0 ? 6.78 : 5.62) * side;
                const planterW = plantIndex === 0 ? 2.81 : 3.14;
                box(group, materials.sand[1], planterX, y + .39, planterZ, planterW, .58, 2.05);
                box(group, materials.lip, planterX, y + .672, planterZ, planterW + .11, .13, 2.16);
                box(group, materials.mulch, planterX, y + .759, planterZ, planterW - .18, .06, 1.83);
            }
            if (index < tiers.length - 1) {
                const stairX = 3.24 * side;
                const edgeZ = z - length / 2 - .39;
                for (let step = 0; step < 4; step++) {
                    box(group, materials.lip, stairX, y + .13 * step, edgeZ - .32 * step, 1.94, .23 + .04 * step, .42);
                }
            }
        }
        box(group, materials.sand[0], 0, y - .23, z, width + .32, .31, length + .06);
        box(group, materials.poolTile, 0, y - .065, z, width, .07, length - .15);
        const lipZ = z + length / 2 - .13;
        const spout = width * .17;
        for (const side of [-1, 1]) {
            box(group, materials.lip, side * (width * .25 + spout * .25), y + .12, lipZ, width / 2 - spout / 2, .21, .31);
        }
        box(group, materials.lip, 0, y + .13, z - length / 2 + .12, width, .20, .3);
        instance(group);
        scene.add(group);
        wallPositions.push(group);
    }
    return wallPositions;
}

function gate(scene, materials) {
    const group = new T.Group();
    const z = -11.64;
    box(group, materials.sand[1], 0, .95, z, 18.2, 1.9, 2.14);
    box(group, materials.paving, 0, 1.94, z, 18.2, .19, 2.22);
    const dark = materials.recess;
    for (let i = -6; i <= 6; i++) {
        const x = i * 1.34;
        box(group, dark, x, 2.98, z - .67, 1.09, 1.84, .14);
        const columns = i === 6 ? [x - .67, x + .67] : [x - .67];
        for (const column of columns) {
            box(group, materials.sand[0], column, 2.87, z + .6, .21, 1.85, .43);
            box(group, materials.lip, column, 2.06, z + .6, .38, .15, .58);
            box(group, materials.lip, column, 3.62, z + .6, .41, .16, .57);
        }
        // Wedge-shaped stone voussoirs preserve a real open, arc-shaped bay.
        for (let wedge = 0; wedge <= 8; wedge++) {
            const angle = wedge * Math.PI / 8;
            const block = box(group, materials.sand[(wedge + 8 + i) % 4],
                x + .54 * Math.cos(angle), 3.53 + .54 * Math.sin(angle), z + .61, .21, .24, .39);
            block.rotation.z = angle;
        }
    }
    box(group, materials.sand[2], 0, 4.143, z, 18.3, .28, 2.36);
    box(group, materials.lip, 0, 4.34, z, 18.48, .14, 2.48);
    box(group, materials.sand[0], 0, 4.56, z, 18.28, .37, 1.85);
    for (let i = -12; i <= 12; i++) {
        box(group, materials.sand[2], i * .69, 4.81, z + .84, .37, .15, .34);
    }
    for (const x of [-7.32, 7.32]) {
        box(group, materials.lip, x, 4.86, z, 2.34, .2, 2.03);
        for (const dx of [-.81, .81]) {
            for (const dz of [-.74, .72]) {
                put(group, stem, materials.sand[0], x + dx, 5.48, z + dz, .14, 1.1, .14);
            }
        }
        box(group, materials.lip, x, 6.02, z, 2.18, .18, 2.12);
        put(group, sphere, materials.roof, x, 6.16, z, 1, .71, .98);
        put(group, sphere, materials.lip, x, 6.92, z, .085, .2, .085);
    }
    instance(group);
    scene.add(group);
    return group;
}

function planting(scene, tiers, materials) {
    const gardens = [];
    const random = randomGenerator(993);
    for (const [index, { y, z }] of tiers.entries()) {
        for (const [sideIndex, side] of [-1, 1].entries()) {
            for (let bed = 0; bed < 2; bed++) {
                const group = new T.Group();
                const scale = bed === 0 ? 1 : .64;
                for (let i = 0; i < 20; i++) {
                    const x = (random() - .5) * 2.33;
                    const z = (random() - .5) * 1.52;
                    const r = .14 + random() * .24;
                    put(group, rock, materials.leaves[i % greens.length], x, r * .48, z, r * 1.16, r, r);
                }
                for (let i = 0; i < (bed === 0 ? 1 : 2); i++) {
                    const x = (bed === 0 ? 0 : i * 1.46 - .73) + random() * .14;
                    const height = (1.65 + random() * .55) * scale;
                    put(group, stem, materials.bark, x, height * .46, 0, .11 * scale, height * .96, .11 * scale);
                    for (let branch = 0; branch < 15; branch++) {
                        const angle = branch * 2.399;
                        const level = random();
                        const reach = Math.sqrt(1 - level * level) * (.43 + random() * .38) * scale;
                        const radius = (.26 + random() * .3) * scale;
                        put(group, crown, materials.leaves[(branch + index) % greens.length],
                            x + Math.cos(angle) * reach, height * (.62 + .50 * level), Math.sin(angle) * reach,
                            radius * 1.12, radius * .84, radius, angle);
                    }
                }
                instance(group);
                group.position.set((bed === 0 ? 6.78 : 5.62) * side, y + .78, z + (bed === 0 ? -1.55 : 1.48));
                scene.add(group);
                gardens.push({ group, delay: index * .024 + bed * .017 + sideIndex * .014 });
            }
        }
    }
    return gardens;
}

function addWater(scene, tiers, texture) {
    const poolGeometry = new T.PlaneGeometry(1, 1, 18, 30).rotateX(-Math.PI / 2);
    const ground = poolGeometry.attributes.position;
    for (let i = 0; i < ground.count; i++) {
        const x = ground.getX(i);
        const z = ground.getZ(i);
        ground.setY(i, Math.sin(x * 68 + z * 4) * Math.cos(z * 37) * .014);
    }
    poolGeometry.computeVertexNormals();
    const pools = [];
    const sheets = [];
    for (const [index, tier] of tiers.entries()) {
        const material = new T.MeshPhysicalMaterial({
            color: new T.Color(0x288d92),
            roughness: .20,
            metalness: .25,
            clearcoat: 1,
            clearcoatRoughness: .21,
            emissive: 0x286a72,
            emissiveIntensity: .4,
            map: texture,
            transparent: true,
            opacity: 0,
            depthWrite: false
        });
        const pool = put(scene, poolGeometry, material, 0, tier.y + .024, tier.z, tier.width - .14, 1, tier.length - .42);
        pool.visible = false;
        pools.push(pool);
        if (index !== 0) {
            const cascade = new T.MeshStandardMaterial({
                color: 0x9dd5b5, emissive: 0x46796a, emissiveIntensity: .39,
                map: texture, roughness: .31, transparent: true, opacity: 0, depthWrite: false
            });
            const sheet = box(scene, cascade, 0, tier.y - .18, tier.z + tier.length / 2 - .13, tier.width * .17, .57, .075);
            sheet.visible = false;
            sheets.push(sheet);
        }
    }
    return { pools, sheets };
}

export function createCourtyard(canvas) {
    const renderer = new T.WebGLRenderer({
        canvas, alpha: true, antialias: true, powerPreference: 'low-power'
    });
    renderer.setClearColor(0x16231a, 0);
    renderer.outputColorSpace = T.SRGBColorSpace;
    renderer.toneMapping = T.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.26;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = T.PCFSoftShadowMap;

    const scene = new T.Scene();
    const camera = new T.PerspectiveCamera(38, 1, .1, 144);
    const hemisphere = new T.HemisphereLight(0xeadccb, 0x52554a, 2.02);
    scene.add(hemisphere);
    const sun = new T.DirectionalLight(0xffe4be, 3.12);
    sun.position.set(-13, 20, 8);
    sun.castShadow = true;
    sun.shadow.camera.left = -22;
    sun.shadow.camera.right = 22;
    sun.shadow.camera.top = 18;
    sun.shadow.camera.bottom = -23;
    sun.shadow.camera.far = 65;
    sun.shadow.bias = -.00016;
    sun.shadow.normalBias = .065;
    sun.shadow.mapSize.set(1536, 1536);
    scene.add(sun);
    const backLight = new T.DirectionalLight(0xa4bba3, .74);
    backLight.position.set(16, 10, -14);
    scene.add(backLight);

    const grain = surfaceTexture('grain');
    const paving = surfaceTexture('paving');
    const ripple = surfaceTexture('water');
    const floor = new T.Mesh(new T.PlaneGeometry(150, 150), new T.ShadowMaterial({ opacity: .34 }));
    floor.rotation.x = -Math.PI / 2;
    floor.position.y = -2;
    floor.receiveShadow = true;
    scene.add(floor);

    const materials = {
        grain, sand: sand.map(color => solid(color, grain)),
        leaves: greens.map(color => solid(color, grain)),
        paving: solid(0xbba681, paving), lip: solid(0xc7b38f, grain),
        soilEdge: solid(0x665441, grain), soilBand: solid(0x8e7455, grain),
        soilTop: solid(0x7c6c52, grain), mulch: solid(0x665341, grain),
        poolTile: solid(0x877b60, paving), recess: solid(0x665445, grain),
        roof: solid(0xa37c55, grain), bark: solid(0x65503c, grain)
    };
    const tiers = [
        { y: .54, z: 7.67, length: 7.2, width: 3.52 },
        { y: 1.08, z: .46, length: 7.2, width: 3.37 },
        { y: 1.62, z: -6.75, length: 7.2, width: 3.2 }
    ];

    buildTerrain(scene, materials);
    const terraces = terrace(scene, tiers, materials);
    const pavilion = gate(scene, materials);
    const gardens = planting(scene, tiers, materials);
    const { pools, sheets } = addWater(scene, tiers, ripple);
    const target = new T.Vector3();
    const night = new T.Color(0xf9be7f);
    const day = new T.Color(0xffe4be);
    let wideScene = false;

    function resize(width, height) {
        camera.aspect = width / height;
        wideScene = width >= 650 && camera.aspect > 1.45;
        camera.fov = camera.aspect < .9 ? 44 : 38;
        camera.updateProjectionMatrix();
        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, width < 600 ? 1.35 : 1.6));
        renderer.setSize(width, height, false);
    }

    function draw(progress) {
        const stone = time(progress, .04, .43);
        const travel = time(progress, .025, .9);
        const hero = time(progress, .52, .94);
        const angle = lerp(.69, -.1, travel);
        const framing = Math.min(1.2, Math.max(.68, camera.aspect));
        const radius = lerp(wideScene ? 36 : 40, wideScene ? 26 : 29.5, hero) / Math.min(1, framing + .095);
        const elevation = lerp(27.5, 11.8, time(progress, .25, .95));
        camera.position.set(Math.sin(angle) * radius, elevation, Math.cos(angle) * radius);
        target.set(0, lerp(-.77, 1.45, hero), lerp(.9, -2.4, hero));
        camera.lookAt(target);

        terraces.forEach((group, index) => {
            const rise = time(progress, .038 + index * .074, .238 + index * .065);
            group.visible = rise > 0;
            group.position.y = lerp(-2.6, 0, rise);
        });
        pavilion.visible = stone > .12;
        pavilion.position.y = lerp(-5.8, 0, time(progress, .14, .43));
        gardens.forEach(({ group, delay }) => {
            const growth = time(progress, .33 + delay, .565 + delay);
            group.visible = growth > 0;
            group.scale.set(lerp(.54, 1, growth), Math.max(.001, growth), lerp(.54, 1, growth));
        });
        pools.forEach((pool, index) => {
            const filling = time(progress, .58 + (2 - index) * .052, .78 + (2 - index) * .042);
            pool.visible = filling > 0;
            pool.material.opacity = filling * .98;
            pool.position.y = tiers[index].y + lerp(-.11, .058, filling);
            pool.scale.z = (tiers[index].length - .42) * lerp(.1, 1, filling);
            pool.position.z = tiers[index].z - (tiers[index].length - .42) * (1 - filling) / 2;
        });
        sheets.forEach((sheet, index) => {
            const flow = time(progress, .7 + (1 - index) * .045, .83 + (1 - index) * .04);
            sheet.visible = flow > 0;
            sheet.material.opacity = flow * .66;
        });
        ripple.offset.set(progress * .21, progress * .76);
        const dusk = time(progress, .56, .92);
        sun.color.copy(day).lerp(night, dusk);
        sun.intensity = lerp(3.12, 2.55, dusk);
        hemisphere.intensity = lerp(2.02, 1.72, dusk);

        renderer.render(scene, camera);
    }

    function destroy() {
        const geometries = new Set();
        const mats = new Set();
        scene.traverse(object => {
            if (object.geometry) geometries.add(object.geometry);
            if (object.material) mats.add(object.material);
            if (object.isInstancedMesh) object.dispose();
        });
        geometries.forEach(geometry => geometry.dispose());
        mats.forEach(material => material.dispose());
        [grain, paving, ripple, sun.shadow.map].forEach(resource => resource?.dispose());
        renderer.dispose();
    }

    return { resize, draw, destroy };
}
