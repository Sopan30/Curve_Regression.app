import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import interpolate
from io import BytesIO

st.set_page_config(page_title="Pump Curve Interpolation", layout="wide")

st.title("Pump Curve Interpolation Tool")

uploaded_file = st.file_uploader(
    "Upload Excel File",
    type=["xlsx", "xls"]
)

numofpoints = st.number_input(
    "Number of Interpolation Points",
    min_value=3,
    value=10,
    step=1
)

if uploaded_file:

    head_df = pd.read_excel(uploaded_file, sheet_name="HeadData")
    power_df = pd.read_excel(uploaded_file, sheet_name="PowerData")

    combined_rows = []
    plot_data = []

    for head_col, power_col in zip(head_df.columns[1:], power_df.columns[1:]):

        flow_head_col = head_df.iloc[:, 0]
        head_vals = head_df[head_col]

        flow_power_col = power_df.iloc[:, 0]
        power_vals = power_df[power_col]

        head_valid = ~head_vals.isna()
        power_valid = ~power_vals.isna()

        if head_valid.sum() >= 3 and power_valid.sum() >= 3:

            min_flow = max(
                flow_head_col[head_valid].min(),
                flow_power_col[power_valid].min()
            )

            max_flow = min(
                flow_head_col[head_valid].max(),
                flow_power_col[power_valid].max()
            )

            if min_flow >= max_flow:
                continue

            local_common_flow = np.linspace(
                min_flow,
                max_flow,
                numofpoints
            )

            f_head = interpolate.interp1d(
                flow_head_col[head_valid],
                head_vals[head_valid],
                kind="quadratic",
                fill_value="extrapolate"
            )

            f_power = interpolate.CubicSpline(
                flow_power_col[power_valid],
                power_vals[power_valid],
                extrapolate=True
            )

            head_interp = f_head(local_common_flow)
            power_interp = f_power(local_common_flow)

            df_interp = pd.DataFrame({
                "Speed": head_col,
                "Flow": local_common_flow,
                "Head": head_interp,
                "Power": power_interp
            })

            combined_rows.append(df_interp)

            plot_data.append({
                "head_col": head_col,
                "power_col": power_col,
                "flow_head": flow_head_col[head_valid],
                "head_vals": head_vals[head_valid],
                "flow_power": flow_power_col[power_valid],
                "power_vals": power_vals[power_valid],
                "interp_flow": local_common_flow,
                "interp_head": head_interp,
                "interp_power": power_interp
            })

    if combined_rows:

        final_df = pd.concat(combined_rows, ignore_index=True)

        st.subheader("Interpolated Data")

        st.dataframe(
            final_df,
            use_container_width=True,
            height=500
        )

        st.subheader("Interpolation Curves")

        for pair in plot_data:

            fig, ax = plt.subplots(1, 2, figsize=(12, 4))

            ax[0].scatter(
                pair["flow_head"],
                pair["head_vals"],
                color="blue",
                label="Original Head"
            )

            ax[0].plot(
                pair["interp_flow"],
                pair["interp_head"],
                color="red",
                label="Interpolated Head"
            )

            ax[0].set_title(
                f"Flow vs Head ({pair['head_col']})"
            )

            ax[0].set_xlabel("Flow")
            ax[0].set_ylabel("Head")
            ax[0].legend()

            ax[1].scatter(
                pair["flow_power"],
                pair["power_vals"],
                color="green",
                label="Original Power"
            )

            ax[1].plot(
                pair["interp_flow"],
                pair["interp_power"],
                color="orange",
                label="Interpolated Power"
            )

            ax[1].set_title(
                f"Flow vs Power ({pair['power_col']})"
            )

            ax[1].set_xlabel("Flow")
            ax[1].set_ylabel("Power")
            ax[1].legend()

            st.pyplot(fig)

        output = BytesIO()

        with pd.ExcelWriter(
            output,
            engine="openpyxl"
        ) as writer:

            final_df.to_excel(
                writer,
                sheet_name="Interpolated",
                index=False
            )

        output.seek(0)

        st.download_button(
            label="Download Interpolated Excel",
            data=output,
            file_name="Interpolated_Output.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    else:
        st.warning("No valid overlapping datasets found.")