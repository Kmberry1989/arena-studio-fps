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
    let defaultModel = null, npcModel = null, npcClips = [], npcPreview = false;
    let mixer = null, action = null, previewPlaying = true;
    const select = document.getElementById('showroom-model');
    const rotate = document.getElementById('showroom-rotate');
    const npcButton = document.getElementById('showroom-npc');
    const clipSelect = document.getElementById('showroom-clip');
    const pauseButton = document.getElementById('showroom-pause');
    const timeline = document.getElementById('showroom-time');
    function reset() {
        yaw = 1.12; pitch = 0.27; zoom = 1; rotating = false;
        rotate.setAttribute('aria-pressed', 'false');
    }
    function change(index) {
        if (index < 0 || index >= select.options.length) return;
        select.selectedIndex = index;
        chooseLibraryModel();
    }
    function chooseLibraryModel() {
        if (npcPreview) setNpcPreview(false);
        chooseModel(select.value);
    }
    select.addEventListener('change', chooseLibraryModel);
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

    function displayModel(root, name) {
        if (mixer) mixer.stopAllAction();
        mixer = null;
        action = null;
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
        if (npcPreview) mixer = new THREE.AnimationMixer(model);
        floor.position.y = -size.y / scale / 2 - 0.04;
        grid.position.y = floor.position.y + 0.001;
        shadow.position.y = floor.position.y + 0.003;
        shadow.scale.set(size.x / scale * 1.8 + 0.15, size.z / scale * 1.3 + 0.1, 1);
        document.getElementById('showroom-name').textContent = name;
        reset();
    }
    function setModel(root, name) {
        defaultModel = { root, name };
        if (!npcPreview) displayModel(root, name);
    }
    function playClip(index) {
        if (!mixer) return;
        mixer.stopAllAction();
        const clip = npcClips[index];
        action = clip ? mixer.clipAction(clip) : null;
        timeline.value = '0';
        if (action) {
            action.play();
            action.paused = !previewPlaying;
        }
    }
    function refreshClips() {
        const selected = clipSelect.value;
        clipSelect.replaceChildren(...npcClips.map((clip, index) => new Option(clip.name, String(index))));
        let idle = npcClips.findIndex(clip => /^idle(?:_|$)/i.test(clip.name));
        if (idle < 0) idle = npcClips.findIndex(clip => /idle/i.test(clip.name));
        if (!npcPreview && idle >= 0) clipSelect.value = String(idle);
        else if (Array.from(clipSelect.options).some(option => option.value === selected)) clipSelect.value = selected;
        else {
            if (idle >= 0) clipSelect.value = String(idle);
        }
        clipSelect.disabled = pauseButton.disabled = !npcClips.length;
    }
    function setNpc(root, clips) {
        const changed = root !== npcModel;
        npcModel = root;
        npcClips = [...clips];
        npcButton.disabled = !root;
        refreshClips();
        if (npcPreview && root && changed) {
            displayModel(root, 'NPC animation preview');
            playClip(Number(clipSelect.value));
        } else if (npcPreview && !action && npcClips.length) playClip(Number(clipSelect.value));
    }
    function setNpcPreview(value) {
        if (!npcModel || !defaultModel) return;
        npcPreview = value;
        npcButton.setAttribute('aria-pressed', String(npcPreview));
        clipSelect.hidden = pauseButton.hidden = timeline.hidden = !npcPreview;
        previewPlaying = true;
        pauseButton.textContent = 'Pause';
        if (npcPreview) {
            displayModel(npcModel, 'NPC animation preview');
            playClip(Number(clipSelect.value));
        } else displayModel(defaultModel.root, defaultModel.name);
    }
    npcButton.addEventListener('click', () => setNpcPreview(!npcPreview));
    clipSelect.addEventListener('change', () => playClip(Number(clipSelect.value)));
    pauseButton.addEventListener('click', () => {
        previewPlaying = !previewPlaying;
        if (action) action.paused = !previewPlaying;
        pauseButton.textContent = previewPlaying ? 'Pause' : 'Play';
    });
    timeline.addEventListener('input', () => {
        if (!action) return;
        previewPlaying = false;
        action.paused = true;
        action.time = Number(timeline.value) / 1000 * action.getClip().duration;
        mixer.update(0);
        pauseButton.textContent = 'Play';
    });
    function setLibrary(options) {
        select.replaceChildren(...options.filter(o => o.value).map(o => new Option(o.text, o.value)));
        select.disabled = !select.options.length;
    }
    function setEnabled(value) { enabled = value; dragging = null; }
    function render(renderer, dt = 0) {
        if (enabled && mixer && previewPlaying) {
            mixer.update(dt);
            if (action?.getClip().duration) timeline.value = String(Math.round(1000 * action.time / action.getClip().duration));
        }
        const aspect = canvas.clientWidth / Math.max(1, canvas.clientHeight);
        camera.aspect = aspect;
        camera.updateProjectionMatrix();
        if (rotating && enabled) yaw += dt * 0.38;
        const distance = Math.max(1.05, 1 / (2 * Math.tan(35 * Math.PI / 360) * Math.min(aspect, 1) * 0.7)) * zoom;
        camera.position.set(distance * Math.sin(yaw) * Math.cos(pitch),
            distance * Math.sin(pitch), distance * Math.cos(yaw) * Math.cos(pitch));
        camera.lookAt(0, 0, 0);
        renderer.render(scene, camera);
    }
    return { setModel, setNpc, setLibrary, setEnabled, render,
        setLoading(value) { select.disabled = value || !select.options.length; },
        select(path) { select.value = path; } };
}
