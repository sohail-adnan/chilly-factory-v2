// Instant search: debounced AJAX (nonce) with client-filter fallback.
(function () {
  "use strict";
  var config = window.exampleSearch || {};
  function wire(root) {
    var input = root.querySelector("[data-search-input]");
    var list = root.querySelector("[data-search-list]");
    var empty = root.querySelector("[data-search-empty]");
    if (!input || !list) return;
    var original = Array.prototype.map.call(
      list.querySelectorAll("[data-search-item]"),
      function (item) { return item.textContent; }
    );
    var sequence = 0;
    var timer = null;
    function render(texts) {
      list.textContent = "";
      texts.forEach(function (entry) {
        var li = document.createElement("li");
        li.setAttribute("data-search-item", "");
        if (entry && entry.url) {
          var link = document.createElement("a");
          link.href = entry.url;
          link.textContent = entry.title;
          li.appendChild(link);
        } else {
          li.textContent = entry;
        }
        list.appendChild(li);
      });
      if (empty) empty.hidden = texts.length !== 0;
    }
    function clientFilter(query) {
      render(original.filter(function (text) {
        return text.toLowerCase().indexOf(query) !== -1;
      }));
    }
    input.addEventListener("input", function () {
      var query = input.value.trim().toLowerCase();
      var mine = ++sequence;
      clearTimeout(timer);
      if (!query) { render(original); return; }
      if (query.length < 2 || !config.ajaxUrl || !config.nonce) {
        clientFilter(query);
        return;
      }
      timer = setTimeout(function () {
        var body = new URLSearchParams({
          action: "example_search",
          q: query,
          _ajax_nonce: config.nonce
        });
        fetch(config.ajaxUrl, { method: "POST", body: body })
          .then(function (response) {
            if (!response.ok) throw new Error("ajax " + response.status);
            return response.json();
          })
          .then(function (payload) {
            if (mine !== sequence) return;
            if (!payload || !payload.success) throw new Error("ajax fail");
            render(payload.data || []);
          })
          .catch(function () {
            if (mine === sequence) clientFilter(query);
          });
      }, 250);
    });
  }
  document.querySelectorAll(".example-search").forEach(wire);
})();
