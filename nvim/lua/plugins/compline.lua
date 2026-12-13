return {
	"AlexvZyl/nordic.nvim",
	lazy = false,
	priority = 1000,
	config = function()
		require("nordic").setup({
			transparent = {
				bg = true,       -- main editor background
				float = false,   -- floating windows (set true if you want these transparent too)
			},
		})
		require("nordic").load()
	end,
}
