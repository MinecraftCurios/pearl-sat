# Pearl · SAT Study

[Open Pearl](https://minecraftcurios.github.io/pearl-sat/)  ·  [Setup guide](https://minecraftcurios.github.io/pearl-sat/downloads/)  ·  [Download counts](https://minecraftcurios.github.io/pearl-sat/downloads/#counts)

Study 3,744 vocabulary entries in 188 short classes. Hear words in context, review completed classes, take a 32-question quiz and follow your accuracy over time. Two original timed exams work offline. Linked papers may need a connection or a local PDF.

## Choose your device

| Device | Download | How to start |
| --- | --- | --- |
| Mac | [Pearl-Mac.zip](https://github.com/MinecraftCurios/pearl-sat/releases/download/v1.0.2/Pearl-Mac.zip) | Double-click the ZIP. Move **Pearl.app** to Applications and open it. Requires macOS 14 or later on Intel or Apple silicon. |
| Windows PC | [Pearl-Windows.zip](https://github.com/MinecraftCurios/pearl-sat/releases/download/v1.0.2/Pearl-Windows.zip) | Right-click the ZIP and choose **Extract All**. Open **Pearl.html** in Edge or Chrome. Keep the media folder, icon and HTML together. |
| iPhone | [Pearl-iPhone.zip](https://github.com/MinecraftCurios/pearl-sat/releases/download/v1.0.2/Pearl-iPhone.zip) | Open the entire ZIP in [HTML Pocket](https://apps.apple.com/app/id6782100367) using the steps below. |
| Android | [Open in Chrome](https://minecraftcurios.github.io/pearl-sat/) | Use **⋮ → Install app** or **Add to Home screen**. There is no separate Android ZIP or APK yet. |

Use the named files above. The automatic GitHub source archives contain the build tools.

### iPhone setup

1. To study right away, [open Pearl in Safari](https://minecraftcurios.github.io/pearl-sat/). Tap **Share → Add to Home Screen** to keep a shortcut.
2. For an offline ZIP, install **HTML Pocket**. Keep **Pearl-iPhone.zip** intact.
3. Preview the ZIP in the app where you received it. Tap **⋯** at the top right and select **Open in Other App → HTML Pocket**. In Files, press and hold the ZIP, tap **Share**, then select **HTML Pocket**.
4. Wait a few seconds. If asked for the starting file, select **index.html**.
5. If you see 237 files or cannot find the share option, open HTML Pocket. In **Projects (项目)** tap **＋** at the top right, tap **Import File (导入文件)** and select the original ZIP.

### If macOS blocks Pearl

The universal Mac app is locally signed. Apple has not notarized it. You can [open the web edition](https://minecraftcurios.github.io/pearl-sat/) without changing security settings. For an offline alternative, Control-click the extracted app, choose **Show Package Contents** and open **Contents → Resources → Pearl.html** in your browser.

### Offline study and backups

In the web app, open **Downloads → Device downloads & setup → Save lessons offline**. Keep the page open until it confirms that saving is complete. Allow about 420 MB for this browser. Browser storage can be cleared by the device.

Progress stays in the browser or app you used. Before switching devices, select **Export backup**, then **Preferences → Import backup** on the other device.

### Download statistics

See [ZIP counts by platform](https://minecraftcurios.github.io/pearl-sat/downloads/#counts) or look for `download_count` beside each asset in the [GitHub release data](https://api.github.com/repos/MinecraftCurios/pearl-sat/releases). The counter adds up the three named ZIPs across public releases. It includes repeat downloads and automated builds. It cannot identify individual learners or measure website visits. Maintainers can see repository visitors in [Insights → Traffic](https://github.com/MinecraftCurios/pearl-sat/graphs/traffic).

### Rebuild this version

Use Python 3.11 or newer with the [original iPhone release](https://github.com/MinecraftCurios/pearl-sat/releases/download/v1.0.2/Pearl-iPhone.zip).

```sh
python3 build.py Pearl-iPhone.zip public
python3 packages.py Pearl-iPhone.zip dist
```

The scripts verify the source archive and desktop document. The Mac wrapper contains the compiled universal launcher, icon and signature resources. Its Swift source is included. The site loads one lesson pack at a time. Credits, source links and font licenses appear under **Sources & credits** in Pearl.

Pearl is an independent study project. College Board does not sponsor or endorse it.
