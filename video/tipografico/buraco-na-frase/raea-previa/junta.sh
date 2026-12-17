cat > tsconfig.json <<'J'
{"compilerOptions":{"jsx":"react-jsx","module":"esnext","moduleResolution":"bundler","resolveJsonModule":true,"paths":{"raea":["./raea-previa/raea.tsx"]}}}
J
bun build buraco.tsx --outfile raea-previa/saida.js --target browser --format iife --define process.env.NODE_ENV='"production"'
