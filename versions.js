// Version selector, shared by every documentation version on the site.
//
// build_docs_site.py adds this script to every page. All versions load the same copy, and the list
// of versions at runtime, so that old versions also link to versions released after them.

(() => {
  // The script is in the site root. Resolving from it works at any page depth, and regardless of
  // whether the site is served from a domain root or a sub path (e.g. github.io/example/).
  const root = new URL(".", document.currentScript.src);
  const current = window.location.pathname.slice(root.pathname.length).split("/")[0];

  function element(tag, properties, ...children) {
    const node = Object.assign(document.createElement(tag), properties);
    node.append(...children);
    return node;
  }

  // The major version is only the first number, or the first two before 1.0 (e.g. 0.1).
  function getMajorVersion(name) {
    return name.match(/^v(0\.\d+|\d+)/)[1];
  }

  // Go to the same page in another version, or to its front page if it does not have that page.
  async function goToVersion(name) {
    const { pathname, search, hash } = window.location;
    const page = pathname.slice(new URL(`${current}/`, root).pathname.length);
    const frontPage = new URL(`${name}/`, root);
    const samePage = new URL(page + search + hash, frontPage);

    const exists = await fetch(samePage, { method: "HEAD" }).then(
      (response) => response.ok,
      () => false,
    );
    window.location.href = exists ? samePage : frontPage;
  }

  function insertSelector([latest, ...versions]) {
    const select = element("select", { title: "Version" });
    select.setAttribute("aria-label", "Version");

    // Versions are sorted, newest first.
    select.append(element("option", { value: latest }, `${latest} (${versions[0]})`));
    let group;
    for (const name of versions) {
      const label = getMajorVersion(name);
      if (group?.label !== label) {
        group = element("optgroup", { label });
        select.append(group);
      }
      group.append(element("option", { value: name }, name));
    }

    select.value = current;
    select.addEventListener("change", () => goToVersion(select.value));
    // Browsers may restore the page as it was left, with the other version selected.
    window.addEventListener("pageshow", () => {
      select.value = current;
    });

    // Class names are those which sphinx_rtd_theme styles.
    const selector = element(
      "div",
      { className: "switch-menus" },
      element("div", { className: "version-switch" }, select),
    );
    // The theme makes it too faint to read. Use the color of the title above it instead.
    selector.style.color = "#fcfcfc";
    select.style.color = "inherit";
    document.querySelector(".wy-side-nav-search > a").after(selector);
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
