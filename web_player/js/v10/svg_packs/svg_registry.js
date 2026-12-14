/**
 * SkolAce V10 SVG Prop Registry & Deterministic Anti-Repeat Engine
 * Exposes window.SkolAceV10SvgRegistry (and module.exports for Node tools).
 * Zero hardcoded hex colors — all props consume var(--v-*) CSS tokens.
 */
(function (root) {
  "use strict";

  const registry = new Map();
  const order = [];

  function normList(val) {
    if (!val) return [];
    return (Array.isArray(val) ? val : [val])
      .map((v) => String(v || "").trim())
      .filter(Boolean);
  }

  /**
   * FNV-1a 32-bit deterministic string hash (never uses Math.random).
   */
  function hashStr(input) {
    const str = String(input || "");
    let h = 0x811c9dc5;
    for (let i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 0x01000193);
    }
    return h >>> 0;
  }

  function escapeXml(text) {
    return String(text ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function wrapSvg(meta, innerMarkup, params = {}) {
    const vb = String(params.viewBox || meta.viewBox || "0 0 420 240");
    const extraCls = params.className ? ` ${String(params.className).trim()}` : "";
    const aria = params.ariaLabel ? ` aria-label="${escapeXml(params.ariaLabel)}"` : ' aria-hidden="true"';
    return (
      `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${escapeXml(vb)}" ` +
      `preserveAspectRatio="xMidYMid meet" class="sp-v10-svg-prop${extraCls}" ` +
      `data-prop-id="${escapeXml(meta.id)}" data-prop-pack="${escapeXml(meta.pack)}" ` +
      `data-prop-style="${escapeXml(meta.style)}"${aria}>` +
      `${innerMarkup}</svg>`
    );
  }

  function normalizeEntry(packName, key, raw) {
    if (!raw || typeof raw !== "object" || typeof raw.render !== "function") {
      throw new Error(`Invalid SVG prop entry '${key || (raw && raw.id)}' in pack '${packName}'.`);
    }
    const id = String(raw.id || key || "").trim();
    if (!id) throw new Error(`SVG prop in pack '${packName}' is missing an id.`);
    return {
      id,
      pack: String(raw.pack || packName || "editorial"),
      style: String(raw.style || "editorial_line"),
      roles: normList(raw.roles),
      tags: normList(raw.tags),
      viewBox: String(raw.viewBox || "0 0 420 240"),
      parts: normList(raw.parts),
      render: raw.render,
    };
  }

  function registerPack(packName, entries) {
    const list = Array.isArray(entries)
      ? entries.map((item) => [item && item.id, item])
      : entries && typeof entries === "object"
      ? Object.entries(entries)
      : [];

    const added = [];
    list.forEach(([key, raw]) => {
      const entry = normalizeEntry(packName, key, raw);
      if (!registry.has(entry.id)) order.push(entry.id);
      registry.set(entry.id, entry);
      added.push(entry.id);
    });
    return added;
  }

  function hasProp(propId) {
    const id = String(propId || "").trim();
    return Boolean(id && registry.has(id));
  }

  function getProp(propId) {
    const id = String(propId || "").trim();
    if (id && registry.has(id)) return registry.get(id);
    if (registry.has("ed_red_pen_sheet")) return registry.get("ed_red_pen_sheet");
    return order.length > 0 ? registry.get(order[0]) : null;
  }

  function renderProp(propId, params = {}) {
    const prop = getProp(propId);
    if (!prop) return "";
    return prop.render(params || {});
  }

  function pickVariant(opts = {}) {
    if (order.length === 0) return null;
    const episodeId = String(opts.episodeId || "default-ep").trim();
    const role = String(opts.role || "").trim();
    const tags = normList(opts.tags).map((t) => t.toLowerCase());
    const excludeIds = new Set(normList(opts.excludeIds));
    const excludeStyles = new Set(normList(opts.excludeStyles));

    const allProps = order.map((id) => registry.get(id));
    let pool = allProps.filter((p) => !excludeIds.has(p.id));
    if (pool.length === 0) pool = allProps;

    const freshStylePool = pool.filter((p) => !excludeStyles.has(p.style));
    if (freshStylePool.length > 0) pool = freshStylePool;

    if (role) {
      const roleMatched = pool.filter((p) => p.roles.includes(role));
      if (roleMatched.length > 0) {
        pool = roleMatched;
      } else {
        const anyFreshRole = allProps.filter((p) => !excludeIds.has(p.id) && p.roles.includes(role));
        if (anyFreshRole.length > 0) pool = anyFreshRole;
      }
    }

    let scored = pool.map((p) => {
      let tagScore = 0;
      if (tags.length > 0) {
        const pTags = new Set(p.tags.map((t) => t.toLowerCase()));
        tags.forEach((t) => {
          if (pTags.has(t)) tagScore += t === "umum" ? 1 : 10;
        });
      }
      return { prop: p, tagScore };
    });

    const maxTagScore = Math.max(...scored.map((s) => s.tagScore));
    if (maxTagScore > 0) {
      // Keep top-matching band when tags are specific, or all tied best matches
      const threshold = maxTagScore >= 10 ? Math.max(10, maxTagScore - 9) : maxTagScore;
      const top = scored.filter((s) => s.tagScore >= threshold);
      if (top.length > 0) scored = top;
    }

    const seed = hashStr(`${episodeId}::${role}`);
    const idx = seed % scored.length;
    return scored[idx].prop;
  }

  function listCatalog() {
    return order.map((id) => {
      const p = registry.get(id);
      return {
        id: p.id,
        pack: p.pack,
        style: p.style,
        roles: [...p.roles],
        tags: [...p.tags],
        viewBox: p.viewBox,
        parts: [...p.parts],
      };
    });
  }

  /**
   * Shared DOM mounting helper for V10 actors: renders prop SVG into a real Element
   * and auto-registers `<actorId>-svg`, `<actorId>:<part>`, and `part-<part>` into refsById.
   */
  function mountPropInto(containerEl, propId, params = {}, refsById = null, actorId = "") {
    const prop = getProp(propId);
    if (!prop || !containerEl) return null;
    const markup = prop.render(params || {});
    if (!markup) return null;

    const temp = document.createElement("div");
    temp.innerHTML = markup.trim();
    const svgNode = temp.firstElementChild;
    if (!svgNode) return null;

    if (params.compact || params.width || params.height) {
      if (params.width) svgNode.setAttribute("width", String(params.width));
      if (params.height) svgNode.setAttribute("height", String(params.height));
    }

    containerEl.appendChild(svgNode);

    if (refsById && typeof refsById === "object") {
      const prefix = String(actorId || params.id || "").trim();
      if (prefix) {
        refsById[`${prefix}-svg`] = svgNode;
        if (!svgNode.getAttribute("data-cue-id")) svgNode.setAttribute("data-cue-id", `${prefix}-svg`);
      }
      svgNode.querySelectorAll("[data-part]").forEach((partEl) => {
        const partName = partEl.getAttribute("data-part");
        if (!partName) return;
        if (prefix) {
          refsById[`${prefix}:${partName}`] = partEl;
          refsById[`${prefix}-svg:${partName}`] = partEl;
        }
        const shortKey = `part-${partName}`;
        if (!refsById[shortKey]) refsById[shortKey] = partEl;
        if (!partEl.getAttribute("data-cue-id")) {
          partEl.setAttribute("data-cue-id", prefix ? `${prefix}:${partName}` : shortKey);
        }
      });
    }

    return { prop, svg: svgNode };
  }

  const api = {
    registerPack,
    hasProp,
    getProp,
    renderProp,
    pickVariant,
    listCatalog,
    mountPropInto,
    helpers: {
      wrapSvg,
      escapeXml,
      hashStr,
    },
  };

  if (typeof globalThis !== "undefined") globalThis.SkolAceV10SvgRegistry = api;
  if (typeof window !== "undefined") window.SkolAceV10SvgRegistry = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
