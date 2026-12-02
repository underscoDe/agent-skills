// Horizontal overflow check, evaluated in the page by cdp.mjs.
// offenders: elements making the page scroll sideways; clipped: elements cut by an ancestor's
// overflow-x. Decorative elements (aria-hidden) are ignored.
(() => {
  const viewport = document.documentElement.clientWidth;
  const isClipped = (el) => {
    for (let parent = el.parentElement; parent && parent !== document.body; parent = parent.parentElement) {
      if (getComputedStyle(parent).overflowX !== 'visible') return true;
    }
    return false;
  };
  const describe = (el) => {
    const r = el.getBoundingClientRect();
    const classes = typeof el.className === 'string' ? el.className.trim().split(/\s+/).slice(0, 4).join('.') : '';
    return `${el.tagName.toLowerCase()}${el.id ? `#${el.id}` : ''}${classes ? `.${classes}` : ''} [${Math.round(r.left)}→${Math.round(r.right)}]`;
  };
  // Children of an overflowing element overflow because of it
  const outermost = (list) => list.filter((el) => !list.some((other) => other !== el && other.contains(el)));
  const overflowing = [...document.body.querySelectorAll('*')].filter((el) => {
    const r = el.getBoundingClientRect();
    return r.width > 0 && (r.right > viewport + 1 || r.left < -1) && !el.closest('[aria-hidden="true"]');
  });
  const visible = overflowing.filter((el) => !isClipped(el));
  const hidden = overflowing.filter((el) => isClipped(el) && getComputedStyle(el).position !== 'absolute');
  return {
    width: viewport,
    scrollWidth: document.documentElement.scrollWidth,
    offenders: outermost(visible).slice(0, 8).map(describe),
    clipped: outermost(hidden).slice(0, 8).map(describe),
  };
})()
