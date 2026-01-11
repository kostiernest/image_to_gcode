# Plotter

**Important: the program runs on Windows only. Cross-platform support is for people who have lots of time.**

It should also be noted that the program requires Python version **<= 3.10**.  
Unfortunately, newer Python versions will cause issues, because the core of the program relies on image vectorization via the `pypotrace` package, and the Windows-adapted version of this package `pypotrace-windows` does not work with newer Python versions.

## Why? For what?
Now we can get to the point of what this program is, why it exists, and how to run it.

Essentially, this is my implementation of converting raster images into **G-code**, which can then be executed by a 3D printer to draw that image on its work surface—if the printer is slightly modified, for example by adding a drawing tool.

The overall, average transformation pipeline the program goes through looks like this:
**convert to grayscale → binarization → vectorization → optional removal of unnecessary elements**.

And that “optional” step can indeed be necessary, because in my implementation I went a bit further and also added a **time limit** that can be passed as one of the parameters in the API.

The idea of this limit is that 3D printers, generally speaking, are not very fast devices, so drawing a single image can take hours. To avoid that, when you specify a limit the program will try to transform the image in such a way that the final drawing time is **below the given limit**.

This is achieved mainly by using different **binarization presets** and by removing the least important elements from the final image.

## Running from the console:
To run via the console, use the `app_cli` package located here: `"scr/app_cli"`. It contains a `__main__.py` module, so you should run that package as it is.

During startup, you can pass the following parameters in the specified order:
- `input_path` - path to the source image  
- `output_path` - path for the exported G-code  
- `printer` - the printer name whose configuration will be used for calculations. Currently supported:  
  `[VZBOT_330_AWD, VORON_2_4, ENDER_3, PRUSA_I3_MK3S, ANYCUBIC_I3_MEGA, CUSTOM]`
- `target_duration` - time limit in seconds  
- `fitting_mode` - how the image is placed on the work surface. Currently supported:  
  `[INSIDE, BY_WIDTH, BY_HEIGHT]`

## Running via GUI:
The GUI is started from the module located here: `"src/app_gui/project_gui.py"`.

Everything there is fairly simple and intuitive:
- You can specify import and export paths.
- Choose a printer preset and an image fitting mode, and also a time limit.
- Then press **“Start convertation”**

In the conversion window, from left to right you can see:
1. Source image
2. Grayscale image
3. Binary image

The program processes the image in exactly this order.

The resulting G-code will draw an image that resembles the **binarized** preview you see on the left.

At the bottom (under the previews), you will see the conversion status. When it finishes, you will be able to choose whether to start converting another image or close the program.
