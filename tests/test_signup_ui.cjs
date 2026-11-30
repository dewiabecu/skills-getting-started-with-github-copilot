const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

test("signup refreshes the activity card without a page reload", async () => {
  class Element {
    constructor() {
      this.children = [];
      this.handlers = {};
      this.value = "";
      this.classList = { add() {}, remove() {} };
    }

    appendChild(child) { this.children.push(child); }
    replaceChildren(...children) { this.children = children; }
    set innerHTML(value) { this.html = value; this.children = []; }
    get options() { return this.children; }
    setAttribute() {}
    addEventListener(event, handler) { this.handlers[event] = handler; }
  }

  const elements = Object.fromEntries(
    ["activities-list", "activity", "signup-form", "message", "email"]
      .map((id) => [id, new Element()])
  );
  elements.activity.appendChild(new Element());
  elements["signup-form"].reset = () => {
    elements.activity.value = "";
    elements.email.value = "";
  };
  let initialize;
  const document = {
    getElementById: (id) => elements[id],
    createElement: () => new Element(),
    addEventListener: (event, handler) => { initialize = handler; },
  };
  const activity = {
    description: "Chess",
    schedule: "Friday",
    max_participants: 4,
    participants: [],
  };
  const fetch = async (url, options) => {
    if (options?.method === "POST") {
      assert.equal(url, "/activities/Chess%20Club/signup?email=student%40example.com");
      activity.participants.push("student@example.com");
      return { ok: true, json: async () => ({ message: "Signed up" }) };
    }
    return { ok: true, json: async () => ({ "Chess Club": activity }) };
  };
  const script = fs.readFileSync(path.join(__dirname, "../src/static/app.js"), "utf8");
  vm.runInNewContext(script, { document, fetch, console, setTimeout() {} });
  initialize();
  await new Promise((resolve) => setImmediate(resolve));

  elements.activity.value = "Chess Club";
  elements.email.value = "student@example.com";
  await elements["signup-form"].handlers.submit({ preventDefault() {} });

  const card = elements["activities-list"].children[0];
  const participant = card.children[0].children[1].children[0];
  assert.equal(participant.children[0].textContent, "student@example.com");
  assert.match(card.html, /3 spots left/);
  assert.equal(elements.activity.options.length, 2);
  assert.equal(elements.message.textContent, "Signed up");
});
