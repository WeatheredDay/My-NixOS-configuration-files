return {
    'nvim-treesitter/nvim-treesitter',
    lazy = false,
    build = ':TSUpdate',
    config =  function()
	require('nvim-treesitter').setup {
	    install_dir = vim.fn.stdpath('data') .. '/site'
	}
	require('nvim-treesitter').install {
	    'lua',
	    'python',
	    'javascript',
	    'nix',
	    'typescript',
	    'rust',
	    'html',
	    'xml',
	    'luau'
	}
	vim.api.nvim_create_autocmd('FileType', {
	    pattern = { '<filetype>' },
	    callback = function()
		vim.treesitter.start()
	    end,
	})
    end
}






