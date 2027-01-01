// Select a named death animation without repeating the previous choice when possible.
export function selectDeathClip(names, preferred, enabled = true, previous = '', random = Math.random) {
    const available = [...new Set(names)];
    const fallback = available.includes(preferred) ? preferred : '';
    if (!enabled) return fallback;
    const candidates = available.filter(name => name === fallback ||
        /death|dying|(?:^|[_ -])die(?:$|[_ -])/i.test(name));
    if (!candidates.length) return fallback;
    const alternatives = candidates.filter(name => name !== previous);
    const pool = alternatives.length ? alternatives : candidates;
    return pool[Math.min(pool.length - 1, Math.floor(random() * pool.length))];
}
