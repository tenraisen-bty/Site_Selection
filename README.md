🏭 Optimized Site Selection Tool (Python + R)
This project is a hybrid decision support system designed to determine the optimal location for establishing new factories or settlements.

The user interface is built using Python (CustomTkinter), while complex optimization and scoring calculations are performed in the backend using the R programming language.

🚀 Features
Hybrid Architecture: The Python interface and the R calculation engine work seamlessly together.

Dynamic Factors: Users can add as many criteria as desired (Labor, Cost, Raw Materials, etc.) via Excel.

Flexible Weighting: "Min/Max" preferences and weight scores for each criterion can be defined directly through the interface.

Distance Penalty: Logistics optimization is performed using an inter-city distance matrix (crfp1_df.xlsx).

Automated Reporting: Results are automatically saved to the desktop in Excel format.

For using without a problem, you should write these in terminal:
pip install -r requirements.txt

Or you can click start.bat 2 times
git clone https://github.com/tenraisen-bty/Site_Selection.git
