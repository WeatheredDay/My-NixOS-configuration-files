local function enable_transparency()
    vim.api.nvim_set_hl(0, "Normal", { bg = "none" })
end

return {
    {
        "joshuablais/compline",
        lazy = false,
        priority = 1000,
        config = function(plugin)
            vim.opt.rtp:append(plugin.dir .. "/nvim")
            package.path = package.path .. ";" .. plugin.dir .. "/nvim/?.lua;" .. plugin.dir .. "/nvim/?/init.lua"
            vim.cmd.colorscheme("compline")
            enable_transparency()
        end
    },
    {
	"nvim-lualine/lualine.nvim",
	dependencies = {
	    "nvim-tree/nvim-web-devicons",
	},
	opts = {
	    theme = 'auto',
	}
    },
}
