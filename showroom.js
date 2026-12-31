import * as THREE from 'three';
import { clone as cloneSkinned } from 'three/addons/utils/SkeletonUtils.js';

export function createShowroom(canvas, chooseModel) {
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x14212e);
    scene.fog = new THREE.Fog(0x14212e, 5, 15);
    const camera = new THREE.PerspectiveCamera(35, 1, 0.01, 50);
    const stage = new THREE.Group();
    scene.add(stage);
    scene.add(new THREE.HemisphereLight(0xd9edff, 0x9cabb9, 4));
    scene.add(new THREE.AmbientLight(0xffffff, 1.5));
    function light(color, intensity, x, y, z) {
        const source = new THREE.DirectionalLight(color, intensity);
        source.position.set(x, y, z);
        scene.add(source);
    }
    light(0xffe7c8, 5, 3, 5, 4);
    light(0x8fcfff, 3, -3, 2, -4);
    light(0xffffff, 2, 4, 1, -2);
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30),
        new THREE.MeshStandardMaterial({ color: 0x1b2b38, roughness: 0.9 }));
    floor.rotation.x = -Math.PI / 2;
    scene.add(floor);
    const grid = new THREE.GridHelper(20, 100, 0x52788a, 0x304958);
    scene.add(grid);
    const shadowCanvas = document.createElement('canvas');
    shadowCanvas.width = shadowCanvas.height = 128;
    const ctx = shadowCanvas.getContext('2d');
    const gradient = ctx.createRadialGradient(64, 64, 3, 64, 64, 62);
    gradient.addColorStop(0, 'rgba(0,0,0,0.65)');
    gradient.addColorStop(0.55, 'rgba(0,0,0,0.28)');
    gradient.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = gradient;
    ctx.fillRect(0, 0, 128, 128);
    const shadow = new THREE.Mesh(new THREE.PlaneGeometry(1, 1),
        new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(shadowCanvas),
            transparent: true, depthWrite: false }));
    shadow.rotation.x = -Math.PI / 2;
    scene.add(shadow);

    let enabled = true, dragging = null, yaw = 1.12, pitch = 0.27, zoom = 1, rotating = false;
    const select = document.getElementById('showroom-model');
    const rotate = document.getElementById('showroom-rotate');
    function reset() {
        yaw = 1.12; pitch = 0.27; zoom = 1; rotating = false;
        rotate.setAttribute('aria-pressed', 'false');
    }
    function change(index) {
        if (index < 0 || index >= select.options.length) return;
        select.selectedIndex = index;
        chooseModel(select.value);
    }
    select.addEventListener('change', () => chooseModel(select.value));
    document.getElementById('showroom-prev').addEventListener('click', () =>
        change((select.selectedIndex - 1 + select.options.length) % select.options.length));
    document.getElementById('showroom-next').addEventListener('click', () =>
        change((select.selectedIndex + 1) % select.options.length));
    document.getElementById('showroom-reset').addEventListener('click', reset);
    document.getElementById('showroom-zoom-in').addEventListener('click', () => {
        zoom = THREE.MathUtils.clamp(zoom / 1.25, 0.55, 3);
    });
    document.getElementById('showroom-zoom-out').addEventListener('click', () => {
        zoom = THREE.MathUtils.clamp(zoom * 1.25, 0.55, 3);
    });
    rotate.addEventListener('click', () => {
        rotating = !rotating;
        rotate.setAttribute('aria-pressed', String(rotating));
    });
    canvas.addEventListener('pointerdown', e => {
        if (!enabled || e.button !== 0) return;
        dragging = { id: e.pointerId, x: e.clientX, y: e.clientY };
        canvas.setPointerCapture(e.pointerId);
    });
    canvas.addEventListener('pointermove', e => {
        if (!enabled || !dragging || dragging.id !== e.pointerId) return;
        yaw -= (e.clientX - dragging.x) * 0.009;
        pitch = THREE.MathUtils.clamp(pitch + (e.clientY - dragging.y) * 0.007, -0.4, 1.35);
        dragging.x = e.clientX; dragging.y = e.clientY;
    });
    for (const event of ['pointerup', 'pointercancel', 'lostpointercapture']) {
        canvas.addEventListener(event, () => { dragging = null; });
    }
    canvas.addEventListener('wheel', e => {
        if (!enabled) return;
        e.preventDefault();
        zoom = THREE.MathUtils.clamp(zoom * Math.exp(e.deltaY * 0.001), 0.55, 3);
    }, { passive: false });

    function setModel(root, name) {
        stage.clear();
        const model = cloneSkinned(root);
        model.updateMatrixWorld(true);
        const bounds = new THREE.Box3().setFromObject(model);
        const center = bounds.getCenter(new THREE.Vector3());
        const size = bounds.getSize(new THREE.Vector3());
        const scale = Math.max(size.x, size.y, size.z, 0.001);
        model.position.sub(center);
        const normalized = new THREE.Group();
        normalized.scale.setScalar(1 / scale);
        normalized.add(model);
        stage.add(normalized);
        floor.position.y = -size.y / scale / 2 - 0.04;
        grid.position.y = floor.position.y + 0.001;
        shadow.position.y = floor.position.y + 0.003;
        shadow.scale.set(size.x / scale * 1.8 + 0.15, size.z / scale * 1.3 + 0.1, 1);
        document.getElementById('showroom-name').textContent = name;
        reset();
    }
    function setLibrary(options) {
        select.replaceChildren(...options.filter(o => o.value).map(o => new Option(o.text, o.value)));
        select.disabled = !select.options.length;
    }
    function setEnabled(value) { enabled = value; dragging = null; }
    function render(renderer, dt = 0) {
        const aspect = canvas.clientWidth / Math.max(1, canvas.clientHeight);
        camera.aspect = aspect;
        camera.updateProjectionMatrix();
        if (rotating && enabled) yaw += dt * 0.38;
        const distance = Math.max(1.05, 1 / (2 * Math.tan(35 * Math.PI / 360) * Math.min(aspect, 1.8) * 0.7)) * zoom;
        camera.position.set(distance * Math.sin(yaw) * Math.cos(pitch),
            distance * Math.sin(pitch), distance * Math.cos(yaw) * Math.cos(pitch));
        camera.lookAt(0, 0, 0);
        renderer.render(scene, camera);
    }
    return { setModel, setLibrary, setEnabled, render,
        setLoading(value) { select.disabled = value || !select.options.length; },
        select(path) { select.value = path; } };
}
