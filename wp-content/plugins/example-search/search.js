// Instant search/filter: hides list items that do not match the query.
(function () {
  "use strict";
  function wire(root) {
    var input = root.querySelector("[data-search-input]");
    var items = Array.prototype.slice.call(
      root.querySelectorAll("[data-search-item]")
    );
    var empty = root.querySelector("[data-search-empty]");
    if (!input || !items.length) return;
    input.addEventListener("input", function () {
      var query = input.value.trim().toLowerCase();
      var visible = 0;
      items.forEach(function (item) {
        var match = item.textContent.toLowerCase().indexOf(query) !== -1;
        item.hidden = !match;
        if (match) visible += 1;
      });
      if (empty) empty.hidden = visible !== 0;
    });
  }
  document.querySelectorAll(".example-search").forEach(wire);
})();
