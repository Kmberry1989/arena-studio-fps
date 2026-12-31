// Repository assets are indexed at build time; the live drawer remains available.
export function createAssetPack() {
    const sounds = {};
    let active = false;
    let music = null;
    let musicEnabled = true;

    function sound(slot) {
        const choices = sounds[slot];
        if (!choices?.length) return false;
        const clip = new Audio(choices[Math.floor(Math.random() * choices.length)]);
        clip.volume = slot === 'footsteps' ? 0.35 : 0.55;
        clip.play().catch(() => {});
        return true;
    }

    function syncMusic() {
        if (!music) return;
        if (active && musicEnabled) music.play().catch(() => {});
        else music.pause();
    }

    const toggle = document.createElement('button');
    toggle.type = 'button';
    toggle.className = 'pack-music-toggle';
    toggle.hidden = true;
    toggle.textContent = 'Music: on';
    toggle.addEventListener('click', () => {
        musicEnabled = !musicEnabled;
        toggle.textContent = `Music: ${musicEnabled ? 'on' : 'off'}`;
        syncMusic();
    });
    document.querySelector('header > div:last-child').append(toggle);
    document.addEventListener('click', e => {
        if (e.target.closest('button') && e.target !== toggle) sound('ui');
    });

    function image(slot, selector, className) {
        if (!files[slot]?.length) return;
        const img = document.createElement('img');
        img.src = files[slot][0];
        img.alt = '';
        img.className = className;
        document.querySelector(selector)?.append(img);
        if (slot === 'crosshair') document.getElementById('crosshair').classList.add('pack-custom-crosshair');
    }

    let files = {};
    async function load(hooks) {
        try {
            const response = await fetch('./assets-manifest.json', { cache: 'no-cache' });
            if (!response.ok) throw new Error(`Manifest HTTP ${response.status}`);
            files = await response.json();
            for (const slot of ['fire', 'reload', 'footsteps', 'ui']) sounds[slot] = files[slot] || [];
            if (files.music?.length) {
                music = new Audio(files.music[0]);
                music.loop = true;
                music.volume = 0.25;
                toggle.hidden = false;
                syncMusic();
            }
            image('logo', '#start-overlay h1', 'pack-logo');
            image('crosshair', '#crosshair', 'pack-crosshair');
            image('hud', 'header > div:first-child', 'pack-hud');

            async function file(path) {
                const res = await fetch(path);
                if (!res.ok) throw new Error(`Asset HTTP ${res.status}: ${path}`);
                return new File([await res.blob()], decodeURIComponent(path.split('/').pop()));
            }
            async function first(slot, handler) {
                if (files[slot]?.length) {
                    try { await handler(await file(files[slot][0])); }
                    catch (error) { console.warn(`Could not load ${slot}`, error); }
                }
            }
            await first(files.npc?.length ? 'npc' : 'character', hooks.enemy);
            for (const path of files.animations || []) {
                try { await hooks.animation([await file(path)]); }
                catch (error) { console.warn('Could not load animation', error); }
            }
            await first('weapon', hooks.weapon);
            for (const slot of ['floor', 'wall', 'sky']) await first(slot, f => hooks.texture(f, slot));
        } catch (error) {
            console.warn('Repository assets unavailable. Serve the project over HTTP.', error);
        }
    }

    return { load, sound, has(slot) { return !!sounds[slot]?.length; },
        setActive(value) { active = value; syncMusic(); } };
}
