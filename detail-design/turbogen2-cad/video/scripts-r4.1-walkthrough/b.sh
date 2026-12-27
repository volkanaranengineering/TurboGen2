cat data.js vid.js > all.js; npx esbuild all.js --bundle --format=iife --outfile=bundle.js --log-level=error
