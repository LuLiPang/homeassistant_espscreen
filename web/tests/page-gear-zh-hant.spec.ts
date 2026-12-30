import { mount } from "@vue/test-utils";
import { nextTick } from "vue";
import { expect, it, vi } from "vitest";
import PageGear from "../src/components/PageGear.vue";
import { i18n, setEditorLanguage, t } from "../src/i18n";

vi.mock("../src/editor/places", () => ({
  placeOffered: (place: string) => place === "console",
  placeOn: () => undefined,
  setConsoleLight: vi.fn(),
  setPlace: vi.fn(),
}));

it("renders the page gear menu and accessible labels in Traditional Chinese", async () => {
  const original = i18n.global.locale.value;
  expect(await setEditorLanguage("zh-Hant")).toBe("zh-Hant");
  const view = mount(PageGear, { props: { id: "one", page: 0 }, attachTo: document.body });
  try {
    const gear = view.get("button.page-gear");
    expect(gear.attributes("title")).toBe("設定此頁面");
    expect(gear.attributes("aria-label")).toBe("設定第 1 頁");
    await gear.trigger("click");
    await nextTick();
    for (const [selector, label] of [[".gear-console", "控制台"], [".gear-bar", "頂端列設定"], [".gear-pager", "底部列與頁面"], [".gear-page", "頁面設定"]]) {
      expect(document.querySelector(`${selector} .ui-menu-text`)?.textContent?.trim(), selector).toBe(label);
    }
    expect(t("editor.link.times", 3)).toBe("3 次");
    expect(t("editor.installer.unfinished.title", { name: "面板" })).toBe("面板 尚未安裝完成");
  } finally {
    view.unmount();
    await setEditorLanguage(original);
  }
});
