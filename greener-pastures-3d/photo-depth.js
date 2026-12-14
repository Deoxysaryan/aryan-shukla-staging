const backgroundVertex = `#version 300 es
    uniform vec2 cover;
    uniform vec2 shift;
    out vec2 sourceUV;
    void main() {
        vec2 vertices[3] = vec2[3](vec2(-1, -1), vec2(3, -1), vec2(-1, 3));
        vec2 screen = vertices[gl_VertexID];
        vec2 cropUV = (screen - shift) / cover;
        sourceUV = vec2(cropUV.x * .5 + .5, .5 - cropUV.y * .5);
        gl_Position = vec4(screen, .9998, 1.);
    }
`;

const photoVertex = `#version 300 es
    layout(location=0) in vec3 pixel;
    uniform vec2 focal;
    uniform vec2 cover;
    uniform vec2 shift;
    uniform vec3 eye;
    uniform vec2 aim;
    out vec2 sourceUV;
    void main() {
        sourceUV = pixel.xy;
        vec2 source = vec2(sourceUV.x * 2. - 1., 1. - sourceUV.y * 2.);
        vec3 position = vec3(source * pixel.z / focal, pixel.z) - eye;
        vec2 c = cos(aim);
        vec2 s = sin(aim);
        vec3 yawed = vec3(c.x * position.x - s.x * position.z,
            position.y, s.x * position.x + c.x * position.z);
        vec3 view = vec3(yawed.x, c.y * yawed.y - s.y * yawed.z,
            s.y * yawed.y + c.y * yawed.z);
        vec2 framed = view.xy * focal * cover + shift * view.z;
        gl_Position = vec4(framed, 1.00753 * view.z - .48180, view.z);
    }
`;

const photoFragment = `#version 300 es
    precision highp float;
    uniform sampler2D colorPhoto;
    in vec2 sourceUV;
    out vec4 rgba;
    void main() {
        rgba = texture(colorPhoto, sourceUV);
    }
`;

const dissolveFragment = `#version 300 es
    precision mediump float;
    uniform sampler2D incomingPhoto;
    uniform float phase;
    in vec2 sourceUV;
    out vec4 rgba;
    void main() {
        vec2 screenUV = vec2(sourceUV.x, 1. - sourceUV.y);
        float sweep = .84 * screenUV.x + .16 * screenUV.y;
        float position = mix(-.23, 1.23, phase);
        float blend = smoothstep(sweep - .23, sweep + .23, position);
        // A soft traveling shadow suppresses the double exposure where the angles overlap.
        float shadow = .49 * 4. * blend * (1. - blend);
        float incoming = (1. - shadow) * blend;
        float coverage = incoming + shadow;
        vec3 color = (texture(incomingPhoto, screenUV).rgb * incoming +
            vec3(.028, .054, .086) * shadow) / max(coverage, .0001);
        rgba = vec4(color, coverage);
    }
`;

const cameraMoves = [[.16, -.06, .45], [-.18, -.035, .37], [.19, -.07, .42], [.20, -.04, .32]];
const clamp = (value, low, high) => Math.max(low, Math.min(high, value));

function compile(gl, type, source) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (gl.getShaderParameter(shader, gl.COMPILE_STATUS)) return shader;
    const error = gl.getShaderInfoLog(shader);
    gl.deleteShader(shader);
    throw new Error(error || 'The photo shader could not compile.');
}

function makeProgram(gl, vertexSource, fields, fragmentSource = photoFragment) {
    const vertex = compile(gl, gl.VERTEX_SHADER, vertexSource);
    const fragment = compile(gl, gl.FRAGMENT_SHADER, fragmentSource);
    const program = gl.createProgram();
    gl.attachShader(program, vertex);
    gl.attachShader(program, fragment);
    gl.linkProgram(program);
    gl.deleteShader(vertex);
    gl.deleteShader(fragment);
    if (gl.getProgramParameter(program, gl.LINK_STATUS)) {
        return { id: program, at: Object.fromEntries(fields.map(field => [field, gl.getUniformLocation(program, field)])) };
    }
    const error = gl.getProgramInfoLog(program);
    gl.deleteProgram(program);
    throw new Error(error || 'The photo program could not link.');
}

async function imageFrom(url) {
    if (!url) throw new Error('Every photo needs a color image and its own depth map.');
    const image = new Image();
    image.crossOrigin = 'anonymous';
    image.src = url;
    await image.decode();
    return image;
}

function contains(points, x, y) {
    let inside = false;
    for (let i = 0, j = points.length - 1; i < points.length; j = i++) {
        const [ax, ay] = points[i];
        const [bx, by] = points[j];
        const crosses = (ay > y) !== (by > y);
        if (crosses && x < ax + (bx - ax) * (y - ay) / (by - ay)) inside = !inside;
    }
    return inside;
}

function readDepth(image, width, height, nearWhite) {
    const surface = document.createElement('canvas');
    surface.width = width;
    surface.height = height;
    const context = surface.getContext('2d', { willReadFrequently: true });
    // Depth is data. Nearest sampling avoids creating artificial depths across boundaries.
    context.imageSmoothingEnabled = false;
    context.drawImage(image, 0, 0, width, height);
    const pixels = context.getImageData(0, 0, width, height).data;
    const values = new Uint8Array(width * height);
    const histogram = new Uint32Array(256);
    for (let i = 0; i < values.length; i++) {
        const gray = pixels[i * 4];
        values[i] = nearWhite ? gray : 255 - gray;
        histogram[values[i]]++;
    }
    function percentile(fraction) {
        let count = 0;
        for (let shade = 0; shade < histogram.length; shade++) {
            count += histogram[shade];
            if (count >= values.length * fraction) return shade;
        }
        return 255;
    }
    const low = percentile(.018);
    const high = Math.max(low + 2, percentile(.986));
    return { values, low, high };
}

function makeDepthMesh(gl, image, aspect, spec) {
    const columns = 160;
    const rows = Math.min(320, Math.max(1, Math.round(columns / aspect)));
    const width = columns + 1;
    const { values, low, high } = readDepth(image, width, rows + 1, spec.nearWhite !== false);
    const depthNear = spec.nearDepth ?? 2.7;
    const depthFar = spec.farDepth ?? 27;
    const attribute = new Float32Array(values.length * 3);
    const pins = spec.pins ?? [];

    for (let row = 0; row <= rows; row++) {
        for (let column = 0; column <= columns; column++) {
            const i = row * width + column;
            const u = column / columns;
            const v = row / rows;
            const disparity = clamp((values[i] - low) / (high - low), 0, 1);
            let inverse = (1 - disparity) / depthFar + disparity / depthNear;
            // Each optional polygon pins a known plane to constant or affine inverse depth.
            const pin = pins.find(candidate => contains(candidate.points, u, v));
            if (pin) {
                if (pin.inverseDepth) {
                    const [a, b, c] = pin.inverseDepth;
                    inverse = clamp(a * u + b * v + c, 1 / depthFar, 1 / depthNear);
                } else {
                    inverse = 1 / clamp(pin.depth, depthNear, depthFar);
                }
            }
            attribute.set([u, v, 1 / inverse], i * 3);
        }
    }

    const indices = new Uint16Array(columns * rows * 6);
    const maximumStep = spec.edgeRatio ?? 1.24;
    let count = 0;
    function triangle(a, b, c) {
        const d = attribute[a * 3 + 2];
        const e = attribute[b * 3 + 2];
        const f = attribute[c * 3 + 2];
        if (Math.max(d, e, f) > Math.min(d, e, f) * maximumStep) return;
        indices[count++] = a;
        indices[count++] = b;
        indices[count++] = c;
    }
    for (let row = 0; row < rows; row++) {
        for (let column = 0; column < columns; column++) {
            const a = row * width + column;
            const b = a + width;
            triangle(a, b, a + 1);
            triangle(a + 1, b, b + 1);
        }
    }
    const vao = gl.createVertexArray();
    const vertices = gl.createBuffer();
    const elements = gl.createBuffer();
    gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, vertices);
    gl.bufferData(gl.ARRAY_BUFFER, attribute, gl.STATIC_DRAW);
    gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
    gl.enableVertexAttribArray(0);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, elements);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, indices.subarray(0, count), gl.STATIC_DRAW);
    gl.bindVertexArray(null);
    return { vao, vertices, elements, count };
}

function makeTexture(gl, image) {
    const texture = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
    return texture;
}

/**
 * Input is { scenes: [{ image, depth, nearWhite?, fovY?, focus?, move?, aimDepth?, pins? }], anchors? }.
 * Each anchor is its corresponding scene's scroll start, as a fraction of the full story.
 * Adjacent viewpoints overlap briefly so their cameras can move through a dissolve.
 */
export async function makePhotoDepth(canvas, options = {}) {
    const specs = options.scenes;
    if (!specs?.length) throw new Error('No courtyard photograph is configured.');
    const anchors = options.anchors ?? specs.map((_, index) => index / specs.length);
    if (anchors.length !== specs.length || anchors[0] !== 0 ||
        !anchors.every((start, i) => start < 1 && (i === 0 || start > anchors[i - 1]))) {
        throw new Error('Courtyard camera anchors must start at zero and increase before the end of the story.');
    }
    const gl = canvas.getContext('webgl2', { alpha: false, antialias: false, powerPreference: 'low-power' });
    if (!gl) throw new Error('The interactive photographs require WebGL 2.');

    const loaded = await Promise.all(specs.map(async spec => {
        const [photo, depth] = await Promise.all([imageFrom(spec.image), spec.still ? undefined : imageFrom(spec.depth)]);
        return { spec, photo, depth };
    }));
    const backdrop = makeProgram(gl, backgroundVertex, ['cover', 'shift']);
    const photo = makeProgram(gl, photoVertex, ['focal', 'cover', 'shift', 'eye', 'aim']);
    const backdropVao = gl.createVertexArray();
    const dissolve = makeProgram(gl, backgroundVertex, ['cover', 'shift', 'phase'], dissolveFragment);
    const renderTarget = gl.createFramebuffer();
    const targetColors = gl.createTexture();
    const targetDepth = gl.createRenderbuffer();
    const transitions = anchors.slice(1).map((anchor, index) => {
        const width = options.dissolves?.[index] ?? .05;
        return { from: index, to: index + 1, start: anchor - width / 2, end: anchor + width / 2 };
    });
    const scenes = loaded.map(({ spec, photo: color, depth }, index) => {
        const aspect = color.naturalWidth / color.naturalHeight;
        const focal = 1 / Math.tan((spec.fovY ?? 46) * Math.PI / 360);
        return {
            mesh: spec.still ? undefined : makeDepthMesh(gl, depth, aspect, spec),
            aspect, focal, texture: makeTexture(gl, color),
            focus: spec.focus ?? [0.5, 0.5],
            move: spec.move ?? cameraMoves[index % cameraMoves.length],
            aimDepth: spec.aimDepth ?? 11,
            slide: spec.slide ?? 0,
            still: spec.still ?? false,
        };
    });
    let stopped = false;
    let targetWidth = 0;
    let targetHeight = 0;
    let targetReady = false;

    function resize(width, height) {
        if (stopped || width < 1 || height < 1) return;
        const scale = Math.min(window.devicePixelRatio || 1, width < 640 ? 1.45 : 1.8);
        const ratio = Math.min(scale, Math.sqrt(3_000_000 / (width * height)));
        const nextWidth = Math.round(width * ratio);
        const nextHeight = Math.round(height * ratio);
        if (targetWidth && canvas.width === nextWidth && canvas.height === nextHeight) return;
        canvas.width = nextWidth;
        canvas.height = nextHeight;
        targetWidth = Math.max(1, Math.round(nextWidth * .85));
        targetHeight = Math.max(1, Math.round(nextHeight * .85));

        gl.bindTexture(gl.TEXTURE_2D, targetColors);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, targetWidth, targetHeight, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
        gl.bindRenderbuffer(gl.RENDERBUFFER, targetDepth);
        gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT16, targetWidth, targetHeight);
        gl.bindFramebuffer(gl.FRAMEBUFFER, renderTarget);
        gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, targetColors, 0);
        gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, targetDepth);
        targetReady = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE;
        gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    }

    function renderScene(index, position, pointerX, pointerY, width, height) {
        const first = transitions[index - 1]?.start ?? 0;
        const last = transitions[index]?.end ?? 1;
        const local = clamp((position - first) / (last - first), 0, 1);
        const scene = scenes[index];
        const smooth = local * local * (3 - 2 * local);
        const interaction = Math.sin(Math.PI * local);
        const eyeX = scene.move[0] * smooth + pointerX * interaction * .046;
        const eyeY = scene.move[1] * smooth + pointerY * interaction * .033;
        const eyeZ = scene.move[2] * smooth;
        const gaze = scene.aimDepth - eyeZ;
        const targetAspect = canvas.width / canvas.height;
        const overscan = 1 + smooth * (scene.still ? .012 : .021);
        const coverX = Math.max(1, scene.aspect / targetAspect) * overscan;
        const coverY = Math.max(1, targetAspect / scene.aspect) * overscan;
        const focusX = scene.focus[0] + scene.slide * smooth;
        const shiftX = (1 - 2 * focusX) * (coverX - 1);
        const shiftY = (2 * scene.focus[1] - 1) * (coverY - 1);

        gl.viewport(0, 0, width, height);
        gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
        gl.activeTexture(gl.TEXTURE0);
        gl.bindTexture(gl.TEXTURE_2D, scene.texture);
        gl.disable(gl.DEPTH_TEST);
        gl.useProgram(backdrop.id);
        gl.uniform2f(backdrop.at.cover, coverX, coverY);
        gl.uniform2f(backdrop.at.shift, shiftX, shiftY);
        gl.bindVertexArray(backdropVao);
        gl.drawArrays(gl.TRIANGLES, 0, 3);

        if (!scene.mesh || local === 0) return;
        gl.enable(gl.DEPTH_TEST);
        gl.useProgram(photo.id);
        gl.uniform2f(photo.at.focal, scene.focal / scene.aspect, scene.focal);
        gl.uniform2f(photo.at.cover, coverX, coverY);
        gl.uniform2f(photo.at.shift, shiftX, shiftY);
        gl.uniform3f(photo.at.eye, eyeX, eyeY, eyeZ);
        gl.uniform2f(photo.at.aim, Math.atan2(-eyeX, gaze), Math.atan2(-eyeY, gaze));
        gl.bindVertexArray(scene.mesh.vao);
        gl.drawElements(gl.TRIANGLES, scene.mesh.count, gl.UNSIGNED_SHORT, 0);
    }

    function draw(progress, pointerX = 0, pointerY = 0) {
        if (stopped || gl.isContextLost()) return;
        const position = clamp(progress, 0, 1);
        const x = clamp(pointerX, -1, 1);
        const y = clamp(pointerY, -1, 1);
        const index = anchors.findLastIndex(anchor => anchor <= position);
        const transition = targetReady && transitions.find(({ start, end }) => start < position && position < end);
        gl.bindFramebuffer(gl.FRAMEBUFFER, null);
        renderScene(transition ? transition.from : index, position, x, y, canvas.width, canvas.height);

        if (transition) {
            gl.bindFramebuffer(gl.FRAMEBUFFER, renderTarget);
            renderScene(transition.to, position, x, y, targetWidth, targetHeight);
            gl.bindFramebuffer(gl.FRAMEBUFFER, null);
            gl.viewport(0, 0, canvas.width, canvas.height);
            gl.disable(gl.DEPTH_TEST);
            gl.enable(gl.BLEND);
            gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
            gl.useProgram(dissolve.id);
            gl.uniform2f(dissolve.at.cover, 1, 1);
            gl.uniform2f(dissolve.at.shift, 0, 0);
            const amount = (position - transition.start) / (transition.end - transition.start);
            const easedPhase = amount * amount * (3 - 2 * amount);
            gl.uniform1f(dissolve.at.phase, (amount + easedPhase) / 2);
            gl.bindTexture(gl.TEXTURE_2D, targetColors);
            gl.bindVertexArray(backdropVao);
            gl.drawArrays(gl.TRIANGLES, 0, 3);
            gl.disable(gl.BLEND);
        }

        gl.bindVertexArray(null);
    }

    function dispose() {
        if (stopped) return;
        stopped = true;
        for (const scene of scenes) {
            gl.deleteTexture(scene.texture);
            if (!scene.mesh) continue;
            gl.deleteVertexArray(scene.mesh.vao);
            gl.deleteBuffer(scene.mesh.vertices);
            gl.deleteBuffer(scene.mesh.elements);
        }
        gl.deleteVertexArray(backdropVao);
        gl.deleteProgram(backdrop.id);
        gl.deleteProgram(photo.id);
        gl.deleteProgram(dissolve.id);
        gl.deleteFramebuffer(renderTarget);
        gl.deleteTexture(targetColors);
        gl.deleteRenderbuffer(targetDepth);
    }

    return { resize, draw, dispose };
}
