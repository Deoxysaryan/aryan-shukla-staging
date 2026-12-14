'use strict';

const nav = document.getElementById('globalNav');
const menu = document.getElementById('mobileMenuBtn');
const drawer = document.getElementById('mobileDrawer');
const closeButton = document.getElementById('mobileCloseBtn');
const mobileServices = document.getElementById('mobileServices');
const mobileServicesTrigger = drawer.querySelector('.mobile-services-toggle');
const desktopServices = document.getElementById('desktopServices');
const desktopServicesTrigger = nav.querySelector('.services-trigger');
const desktopServicesMenu = desktopServices.closest('.services-menu');
const obscuredContent = [nav, document.getElementById('app'), document.querySelector('footer')];

function setDesktopServices(open) {
    desktopServicesMenu.classList.toggle('open', open);
    desktopServicesTrigger.setAttribute('aria-expanded', String(open));
    desktopServices.inert = !open;
}

function setMobileServices(open) {
    mobileServices.classList.toggle('open', open);
    mobileServicesTrigger.setAttribute('aria-expanded', String(open));
    mobileServices.hidden = !open;
    mobileServices.inert = !open;
}

function setDrawer(open, restoreFocus = false) {
    if (open === drawer.classList.contains('open')) return;
    obscuredContent.forEach(element => { element.inert = open; });
    drawer.inert = !open;
    drawer.classList.toggle('open', open);
    drawer.setAttribute('aria-hidden', String(!open));
    menu.setAttribute('aria-expanded', String(open));
    document.body.classList.toggle('mobile-navigation-open', open);
    if (open) closeButton.focus();
    else {
        setMobileServices(false);
        if (restoreFocus) menu.focus();
    }
}

desktopServicesTrigger.addEventListener('click', () => setDesktopServices(desktopServices.inert));
desktopServicesMenu.addEventListener('focusout', event => {
    if (event.relatedTarget && !desktopServicesMenu.contains(event.relatedTarget)) setDesktopServices(false);
});
mobileServicesTrigger.addEventListener('click', () => setMobileServices(mobileServices.hidden));
menu.addEventListener('click', () => setDrawer(true));
closeButton.addEventListener('click', () => setDrawer(false, true));
drawer.addEventListener('click', event => {
    if (event.target === drawer || event.target.closest('a')) setDrawer(false);
});
document.addEventListener('click', event => {
    if (!desktopServicesMenu.contains(event.target)) setDesktopServices(false);
});
document.addEventListener('keydown', event => {
    const drawerOpen = !drawer.inert;
    if (event.key === 'Escape') {
        if (drawerOpen) setDrawer(false, true);
        else if (!desktopServices.inert) {
            setDesktopServices(false);
            desktopServicesTrigger.focus();
        }
    } else if (event.key === 'Tab' && drawerOpen) {
        const controls = [...drawer.querySelectorAll('a[href], button:not([disabled])')]
            .filter(element => !element.closest('[hidden], [inert]'));
        const first = controls[0];
        const last = controls.at(-1);
        const movingPastLast = !event.shiftKey && document.activeElement === last;
        const movingBeforeFirst = event.shiftKey && document.activeElement === first;
        if (movingPastLast || movingBeforeFirst) {
            event.preventDefault();
            (movingBeforeFirst ? last : first).focus();
        }
    }
});

const hero = document.querySelector('.gp-depth-hero');
const canvas = document.getElementById('courtyardDepth');
const photo = document.getElementById('courtyardPhoto');
const depthAllowed = window.matchMedia('(min-width: 901px) and (prefers-reduced-motion: no-preference)');
const connection = navigator.connection;
let scene = null;
let frame = 0;
let rendererUnavailable = false;

const vertexSource = `
    attribute vec2 aPosition;
    varying vec2 vFrame;

    void main() {
        gl_Position = vec4(aPosition, 0.0, 1.0);
        vFrame = vec2(aPosition.x * 0.5 + 0.5, 0.5 - aPosition.y * 0.5);
    }
`;

const fragmentSource = `
    #ifdef GL_FRAGMENT_PRECISION_HIGH
    precision highp float;
    #else
    precision mediump float;
    #endif

    varying vec2 vFrame;
    uniform sampler2D uPhoto;
    uniform vec2 uCover;
    uniform float uProgress;

    float canopyMask(vec2 point, vec2 center, vec2 radius) {
        return 1.0 - smoothstep(0.37, 1.0, length((point - center) / radius));
    }

    void main() {
        vec2 uv = vec2(0.5, 0.52) + (vFrame - 0.5) * uCover;

        // The depth field traces the camera view of the courtyard, not a generic zoom.
        float terrace = smoothstep(0.48, 0.91, uv.y);
        float leftTrees = canopyMask(uv, vec2(0.18, 0.82), vec2(0.25, 0.20));
        float rightTrees = canopyMask(uv, vec2(0.73, 0.86), vec2(0.19, 0.19));
        float foreground = smoothstep(0.82, 0.98, uv.y);
        float centralPool = canopyMask(uv, vec2(0.51, 0.75), vec2(0.11, 0.16));
        float depth = mix(0.08, 0.68, terrace);
        depth = max(depth, max(0.90 * leftTrees, 0.93 * rightTrees));
        depth = mix(depth, 0.40, centralPool * 0.44);
        depth = max(depth, foreground);

        // Roof and sky move slightly, the pool moves farther, and nearby plants move fastest.
        vec2 shift = vec2(-0.003 - 0.026 * depth, 0.005 + 0.053 * depth) * uProgress;
        gl_FragColor = texture2D(uPhoto, clamp(uv + shift, 0.001, 0.999));
    }
`;

function compile(gl, shaderType, code) {
    const shader = gl.createShader(shaderType);
    gl.shaderSource(shader, code);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
        gl.deleteShader(shader);
        throw Error('Unable to compile the courtyard depth shader.');
    }
    return shader;
}

function initializeScene() {
    const gl = canvas.getContext('webgl', {
        alpha: false,
        antialias: false,
        depth: false,
        stencil: false,
        powerPreference: 'low-power',
        failIfMajorPerformanceCaveat: true
    });
    if (!gl) return null;

    const vertex = compile(gl, gl.VERTEX_SHADER, vertexSource);
    const fragment = compile(gl, gl.FRAGMENT_SHADER, fragmentSource);
    const program = gl.createProgram();
    gl.attachShader(program, vertex);
    gl.attachShader(program, fragment);
    gl.linkProgram(program);
    gl.deleteShader(vertex);
    gl.deleteShader(fragment);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
        gl.deleteProgram(program);
        return null;
    }

    gl.useProgram(program);
    const mesh = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, mesh);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const position = gl.getAttribLocation(program, 'aPosition');
    gl.enableVertexAttribArray(position);
    gl.vertexAttribPointer(position, 2, gl.FLOAT, false, 0, 0);

    const texture = gl.createTexture();
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, photo);
    if (gl.getError() !== gl.NO_ERROR) return null;
    gl.uniform1i(gl.getUniformLocation(program, 'uPhoto'), 0);
    return {
        gl,
        imageAspect: photo.naturalWidth / photo.naturalHeight,
        cover: gl.getUniformLocation(program, 'uCover'),
        progress: gl.getUniformLocation(program, 'uProgress')
    };
}

function paint() {
    frame = 0;
    nav.classList.toggle('is-scrolled', window.scrollY > 50);

    if (!depthAllowed.matches || connection?.saveData || rendererUnavailable) {
        hero.dataset.depthState = 'still';
        return;
    }
    if (!photo.complete || !photo.naturalWidth) return;
    const rect = hero.getBoundingClientRect();
    if (!rect.width || !rect.height || rect.bottom <= 0 || rect.top >= window.innerHeight) return;

    if (!scene) {
        try {
            scene = initializeScene();
        } catch {
            rendererUnavailable = true;
            return;
        }
        if (!scene) {
            rendererUnavailable = true;
            return;
        }
    }

    const { gl, imageAspect, cover, progress } = scene;
    const ratio = Math.min(window.devicePixelRatio || 1, 1.6, 1900 / rect.width, 1200 / rect.height);
    const width = Math.max(1, Math.round(rect.width * ratio));
    const height = Math.max(1, Math.round(rect.height * ratio));
    if (canvas.width !== width || canvas.height !== height) {
        canvas.width = width;
        canvas.height = height;
        gl.viewport(0, 0, width, height);
    }

    const frameAspect = rect.width / rect.height;
    // Overscan provides real source pixels throughout the shift, including at the frame edges.
    const overscan = 0.85;
    gl.uniform2f(cover, Math.min(frameAspect / imageAspect, 1) * overscan,
        Math.min(imageAspect / frameAspect, 1) * overscan);
    const scroll = Math.max(0, Math.min(1, -rect.top / (rect.height * 0.68)));
    const movement = scroll * (1.45 - 0.45 * scroll);
    gl.uniform1f(progress, movement);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    hero.dataset.depthProgress = movement.toFixed(3);
    hero.dataset.depthState = 'active';
}

function schedule() {
    if (!frame) frame = requestAnimationFrame(paint);
}

canvas.addEventListener('webglcontextlost', () => {
    rendererUnavailable = true;
    hero.dataset.depthState = 'still';
});
photo.addEventListener('load', schedule);
window.addEventListener('scroll', schedule, { passive: true });
window.addEventListener('resize', () => {
    if (window.innerWidth > 900) setDrawer(false);
    schedule();
});
depthAllowed.addEventListener('change', schedule);
connection?.addEventListener('change', schedule);
schedule();
