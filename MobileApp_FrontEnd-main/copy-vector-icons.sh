#!/bin/bash
# Script to copy react-native-vector-icons fonts to Android
mkdir -p android/app/src/main/assets/fonts
cp node_modules/react-native-vector-icons/Fonts/*.ttf android/app/src/main/assets/fonts/

