// Version selector, shared by every documentation version on the site.
//
// build_docs_site.py adds this script to every page. All versions load the same copy, and the list
// of versions at runtime, so that old versions also link to versions released after them.

(() => {
  // The script is in the site root. Resolving from it works at any page depth, and regardless of
  // whether the site is served from a domain root or a sub path (e.g. github.io/pycli2/).
  const root = new URL(".", document.currentScript.src);
  const current = window.location.pathname.slice(root.pathname.length).split("/")[0];

  function element(tag, properties, ...children) {
    const node = Object.assign(document.createElement(tag), properties);
    node.append(...children);
    return node;
  }

  function insertSelector(versions) {
    const links = versions.map((name) => {
      const link = element("a", { href: new URL(`${name}/`, root).href }, name);
      return element("dd", {}, name === current ? element("strong", {}, link) : link);
    });

    // Class names and data attributes are those which sphinx_rtd_theme styles and makes clickable.
    const toggle = element(
      "span",
      { className: "rst-current-version" },
      element("span", { className: "fa fa-book" }, " Versions"),
      ` ${current} `,
      element("span", { className: "fa fa-caret-down" }),
    );
    toggle.dataset.toggle = "rst-current-version";

    const selector = element(
      "div",
      { className: "rst-versions" },
      toggle,
      element(
        "div",
        { className: "rst-other-versions" },
        element("dl", {}, element("dt", {}, "Versions"), ...links),
      ),
    );
    selector.dataset.toggle = "rst-versions";
    selector.setAttribute("role", "note");
    selector.setAttribute("aria-label", "Versions");
    document.body.append(selector);
  }

  document.addEventListener("DOMContentLoaded", async () => {
    try {
      const response = await fetch(new URL("versions.json", root));
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      insertSelector(await response.json());
    } catch (error) {
      // The documentation is fully usable without the selector.
      console.warn("Could not load documentation versions:", error);
    }
  });
})();
