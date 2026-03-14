/**
 * html_to_pdf.js — Convert HTML to PDF using Puppeteer.
 * Usage: node html_to_pdf.js <input.html> <output.pdf>
 */
const puppeteer = require('puppeteer');
const fs = require('fs');

async function htmlToPdf(htmlPath, pdfPath) {
    const browser = await puppeteer.launch({
        headless: 'new',
        args: ['--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage']
    });

    const page = await browser.newPage();
    const html = fs.readFileSync(htmlPath, 'utf-8');

    await page.setContent(html, { waitUntil: 'networkidle0', timeout: 30000 });
    await page.evaluateHandle('document.fonts.ready');

    await page.pdf({
        path: pdfPath,
        format: 'A4',
        printBackground: true,
        margin: { top: '20mm', right: '20mm', bottom: '20mm', left: '20mm' },
        displayHeaderFooter: false
    });

    await browser.close();
    console.log(JSON.stringify({ status: 'success', input: htmlPath, output: pdfPath }));
}

const args = process.argv.slice(2);
if (args.length < 2) {
    console.error('Usage: node html_to_pdf.js <input.html> <output.pdf>');
    process.exit(1);
}

htmlToPdf(args[0], args[1]).catch(err => {
    console.error(JSON.stringify({ status: 'error', message: err.message }));
    process.exit(1);
});
