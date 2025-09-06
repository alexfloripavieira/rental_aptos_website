const fs = require('fs');
const path = require('path');

function generateSitemap() {
  const buildPath = path.join(__dirname, '../build');
  const sitemapPath = path.join(buildPath, 'sitemap.xml');
  
  // Base URL do site (será configurado via variável de ambiente em produção)
  const baseUrl = process.env.REACT_APP_SITE_URL || 'https://seusite.com.br';
  
  const currentDate = new Date().toISOString().split('T')[0];
  
  const urls = [
    { loc: '/', priority: '1.0', changefreq: 'weekly' },
    { loc: '/imoveis', priority: '0.9', changefreq: 'daily' },
    // Adicionar mais URLs conforme necessário
  ];

  const sitemap = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls.map(url => `  <url>
    <loc>${baseUrl}${url.loc}</loc>
    <lastmod>${currentDate}</lastmod>
    <changefreq>${url.changefreq}</changefreq>
    <priority>${url.priority}</priority>
  </url>`).join('\n')}
</urlset>`;

  if (!fs.existsSync(buildPath)) {
    console.log('Pasta build não encontrada. Execute npm run build primeiro.');
    return;
  }

  fs.writeFileSync(sitemapPath, sitemap);
  console.log('Sitemap gerado com sucesso:', sitemapPath);
}

generateSitemap();