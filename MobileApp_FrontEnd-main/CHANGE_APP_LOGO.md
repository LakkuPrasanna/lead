# How to Change the App Logo

This guide will help you replace the default app logo with your custom logo for both Android and iOS.

## Prerequisites

You need a logo image (PNG format) that is:
- Square (1:1 aspect ratio)
- At least 1024x1024 pixels (for best quality)
- Transparent background (recommended)
- High resolution

## Step 1: Prepare Your Logo

1. Create or obtain your logo image
2. Ensure it's a square PNG file
3. Name it `app_logo.png` and place it in the `LeadMobileApp` root directory

## Step 2: Generate Required Sizes

### Android Icon Sizes Required:
- **mdpi**: 48x48 pixels
- **hdpi**: 72x72 pixels  
- **xhdpi**: 96x96 pixels
- **xxhdpi**: 144x144 pixels
- **xxxhdpi**: 192x192 pixels

You need both:
- `ic_launcher.png` (square icon)
- `ic_launcher_round.png` (round icon - same image, will be automatically rounded by Android)

### iOS Icon Sizes Required:
- 40x40 (2x = 80px, 3x = 120px)
- 60x60 (2x = 120px, 3x = 180px)
- 1024x1024 (App Store icon)

## Step 3: Quick Method (Using Online Tools)

1. Go to one of these online icon generators:
   - https://www.appicon.co/
   - https://icon.kitchen/
   - https://www.makeappicon.com/

2. Upload your `app_logo.png` (1024x1024 recommended)

3. Download the generated icon sets

4. For Android: Extract and replace files in:
   ```
   android/app/src/main/res/mipmap-mdpi/
   android/app/src/main/res/mipmap-hdpi/
   android/app/src/main/res/mipmap-xhdpi/
   android/app/src/main/res/mipmap-xxhdpi/
   android/app/src/main/res/mipmap-xxxhdpi/
   ```

5. For iOS: Extract and replace files in:
   ```
   ios/LeadMobileApp/Images.xcassets/AppIcon.appiconset/
   ```

## Step 4: Manual Method

If you prefer to do it manually or use image editing software:

### Android:
1. Resize your logo to each required size
2. Save as `ic_launcher.png` in each mipmap folder
3. For round icons, create a circular version or use the same image (Android will handle rounding)

### iOS:
1. Resize your logo to: 40x40, 60x60, 1024x1024
2. Create @2x and @3x versions (multiply by 2 and 3)
3. Replace the files in `ios/LeadMobileApp/Images.xcassets/AppIcon.appiconset/`
4. Update `Contents.json` if filenames change

## Step 5: Rebuild the App

After replacing the icons:

### Android:
```bash
cd android
./gradlew clean
cd ..
npm run android
```

### iOS:
```bash
cd ios
pod install
cd ..
npm run ios
```

## Important Notes:

1. **Clear cache**: After changing icons, you may need to:
   - Uninstall the app from your device/emulator
   - Clear build cache: `cd android && ./gradlew clean`
   - Rebuild the app

2. **File names**: Keep the exact filenames (`ic_launcher.png`, etc.) - don't rename them

3. **Format**: Use PNG format only, no JPG or other formats

4. **Transparency**: If your logo has transparency, ensure the PNG supports it

## Troubleshooting:

- If icons don't update: Uninstall the app completely and reinstall
- If icons look blurry: Ensure you're using high-resolution source images
- If build fails: Check that all required sizes are present in all folders

