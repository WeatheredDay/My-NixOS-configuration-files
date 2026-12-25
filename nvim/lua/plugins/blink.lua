return {
  "saghen/blink.cmp",
  version = "1.*",
  opts = {
    keymap = { preset = "enter" },
    completion = {
      menu = { auto_show = true, border = "rounded" },
      documentation = { auto_show = true, window = { border = "rounded" } },
    },
    sources = {
      default = { "lsp", "path", "snippets", "buffer" },
    },
  },
}
