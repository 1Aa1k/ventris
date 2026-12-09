/**
 * SatNOGS Decoders
 * Auto-load all decoders
 */

const fs = require('fs');
const path = require('path');

const jsDir = path.join(__dirname, 'js');
const decoders = {};

// Auto-load all .js files
if (fs.existsSync(jsDir)) {
  fs.readdirSync(jsDir)
    .filter(f => f.endsWith('.js'))
    .forEach(f => {
      const name = f.replace('.js', '');
      try {
        decoders[name] = require(path.join(jsDir, f));
      } catch (error) {
        console.warn(
          `WARNING: Import of decoder '${name}' failed.\n` +
          ` Error: ${error.message}`
        );
      }
    });
}

module.exports = decoders;
