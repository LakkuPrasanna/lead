/**
 * Helper script to update app icons
 * 
 * Usage:
 * 1. Place your logo as 'app_logo.png' in the root directory (1024x1024 recommended)
 * 2. Run: node update-app-icon.js
 * 
 * This script will resize your logo to all required sizes for Android and iOS
 * 
 * Note: Requires 'sharp' package. Install with: npm install --save-dev sharp
 */

const fs = require('fs');
const path = require('path');

// Check if sharp is available
let sharp;
try {
  sharp = require('sharp');
} catch (e) {
  console.error('Error: "sharp" package is required. Install it with: npm install --save-dev sharp');
  process.exit(1);
}

const logoPath = path.join(__dirname, 'app_logo.png');
const outputDir = __dirname;

// Android icon sizes
const androidSizes = {
  'mdpi': 48,
  'hdpi': 72,
  'xhdpi': 96,
  'xxhdpi': 144,
  'xxxhdpi': 192
};

// iOS icon sizes (base sizes, will create @2x and @3x)
const iosSizes = [
  { size: 40, scale: 2, filename: 'Icon-App-20x20@2x.png' },
  { size: 40, scale: 3, filename: 'Icon-App-20x20@3x.png' },
  { size: 29, scale: 2, filename: 'Icon-App-29x29@2x.png' },
  { size: 29, scale: 3, filename: 'Icon-App-29x29@3x.png' },
  { size: 40, scale: 2, filename: 'Icon-App-40x40@2x.png' },
  { size: 40, scale: 3, filename: 'Icon-App-40x40@3x.png' },
  { size: 60, scale: 2, filename: 'Icon-App-60x60@2x.png' },
  { size: 60, scale: 3, filename: 'Icon-App-60x60@3x.png' },
  { size: 1024, scale: 1, filename: 'Icon-App-1024x1024@1x.png' }
];

async function generateAndroidIcons() {
  console.log('Generating Android icons...');
  
  if (!fs.existsSync(logoPath)) {
    console.error(`Error: ${logoPath} not found!`);
    console.error('Please place your logo as "app_logo.png" in the root directory.');
    return;
  }

  for (const [density, size] of Object.entries(androidSizes)) {
    const dir = path.join(outputDir, 'android', 'app', 'src', 'main', 'res', `mipmap-${density}`);
    
    // Ensure directory exists
    if (!fs.existsSync(dir)) {
      fs.mkdirSync(dir, { recursive: true });
    }

    const outputPath = path.join(dir, 'ic_launcher.png');
    const outputPathRound = path.join(dir, 'ic_launcher_round.png');

    try {
      // Generate square icon
      await sharp(logoPath)
        .resize(size, size, {
          fit: 'contain',
          background: { r: 255, g: 255, b: 255, alpha: 0 }
        })
        .png()
        .toFile(outputPath);

      // Generate round icon (same as square for now, Android will handle rounding)
      await sharp(logoPath)
        .resize(size, size, {
          fit: 'contain',
          background: { r: 255, g: 255, b: 255, alpha: 0 }
        })
        .png()
        .toFile(outputPathRound);

      console.log(`✓ Generated ${density} icons (${size}x${size})`);
    } catch (error) {
      console.error(`Error generating ${density} icons:`, error.message);
    }
  }
}

async function generateIOSIcons() {
  console.log('Generating iOS icons...');
  
  if (!fs.existsSync(logoPath)) {
    console.error(`Error: ${logoPath} not found!`);
    return;
  }

  const iosDir = path.join(outputDir, 'ios', 'LeadMobileApp', 'Images.xcassets', 'AppIcon.appiconset');
  
  if (!fs.existsSync(iosDir)) {
    console.error(`Error: iOS icons directory not found: ${iosDir}`);
    return;
  }

  for (const icon of iosSizes) {
    const pixelSize = icon.size * icon.scale;
    const outputPath = path.join(iosDir, icon.filename);

    try {
      await sharp(logoPath)
        .resize(pixelSize, pixelSize, {
          fit: 'contain',
          background: { r: 255, g: 255, b: 255, alpha: 0 }
        })
        .png()
        .toFile(outputPath);

      console.log(`✓ Generated ${icon.filename} (${pixelSize}x${pixelSize})`);
    } catch (error) {
      console.error(`Error generating ${icon.filename}:`, error.message);
    }
  }
}

async function main() {
  console.log('App Icon Generator');
  console.log('==================\n');

  if (!fs.existsSync(logoPath)) {
    console.error(`Error: app_logo.png not found in ${__dirname}`);
    console.error('\nPlease:');
    console.error('1. Place your logo as "app_logo.png" in the root directory');
    console.error('2. Ensure it is at least 1024x1024 pixels');
    console.error('3. Run this script again');
    process.exit(1);
  }

  await generateAndroidIcons();
  console.log('');
  await generateIOSIcons();
  
  console.log('\n✓ Icon generation complete!');
  console.log('\nNext steps:');
  console.log('1. Clean and rebuild your app');
  console.log('2. For Android: cd android && ./gradlew clean && cd .. && npm run android');
  console.log('3. For iOS: cd ios && pod install && cd .. && npm run ios');
  console.log('4. Uninstall the app from your device/emulator before reinstalling');
}

main().catch(console.error);

