# Pump Curve Interpolation Tool

This Streamlit app interpolates pump performance curves (Head and Power) from an input Excel workbook and produces a consolidated interpolated dataset and plots.

## Features
- Reads Head and Power data from an Excel file with two sheets: `HeadData` and `PowerData`.
- Interpolates Head (quadratic) and Power (cubic spline) onto a common flow grid for each matching speed column.
- Displays the interpolated table and plots for each speed pair.
- Exports the combined interpolated results to an Excel file for download.

## Expected Excel input format
- Sheet `HeadData`:
  - First column: Flow values
  - Subsequent columns: Head values for different speeds (column headers used as the Speed label)
- Sheet `PowerData`:
  - First column: Flow values
  - Subsequent columns: Power values for different speeds (column headers should align with the head sheet order)

Each dataset should contain at least 3 valid (non-empty) points per speed to allow interpolation.

## How it works
- The app locates overlapping flow ranges between the head and power datasets for each speed pair.
- It generates a common flow grid (user-selectable number of points) over the overlapping range.
- Head is interpolated using a quadratic interpolator (scipy.interpolate.interp1d with kind="quadratic").
- Power is interpolated using a cubic spline (scipy.interpolate.CubicSpline).

## Usage
1. Install dependencies (recommended in a virtual environment):

   pip install -r requirements.txt

   If you don't have a requirements file, install the essentials:

   pip install streamlit pandas numpy matplotlib scipy openpyxl

2. Run the app:

   streamlit run app.py

3. In the app UI:
- Upload your Excel file (.xlsx or .xls).
- Choose the number of interpolation points (minimum 3).
- View the interpolated table and curves.
- Download the interpolated results as `Interpolated_Output.xlsx`.

## Notes & Tips
- Column order of speed columns in `HeadData` and `PowerData` is used to pair head and power curves. Ensure they correspond.
- If there is no overlapping flow range for a speed pair, that pair will be skipped.
- The app extrapolates outside the original flow range (SciPy interpolators are configured to extrapolate). Use caution when interpreting extrapolated values.

## Dependencies
- Python 3.8+
- streamlit
- pandas
- numpy
- matplotlib
- scipy
- openpyxl (for Excel output)

## License
Add a license if you want to make this project open source.

## Author
Sopan30
