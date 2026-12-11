import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# إعداد الصفحة
st.set_page_config(page_title="PNGE5212 EOR Screening Tool - ID 141746", layout="wide")

st.title("🛢️ Interactive EOR Learning & Calculation Tool")
st.markdown("**Course:** PNGE5212 | **Student ID:** 141746 (**Case B** Baseline)")

# --- الشريط الجانبي: المدخلات التفاعلية (Case B الافتراضية) ---
st.sidebar.header("⚙️ Reservoir & Fluid Inputs (Case B)")
st.sidebar.info("Change values below to recalculate all modules and plots automatically.")

mu_o = st.sidebar.number_input("Oil Viscosity μo (cP)", value=11.0, step=0.5)
k = st.sidebar.number_input("Permeability k (mD)", value=90.0, step=5.0)
q = st.sidebar.number_input("Injection Rate q (res m³/day)", value=100.0, step=5.0)
Ev = st.sidebar.number_input("Contacted Fraction Ev (0 to 1)", value=0.58, step=0.01)
f_sigma = st.sidebar.number_input("IFT Multiplier fσ (σ_new / σ_init)", value=1.0, step=0.05)
mu_selected = st.sidebar.number_input("Selected Injectant Viscosity μinj (cP)", value=6.0, step=0.5)

with st.sidebar.expander("📌 Fixed / Declared Parameters"):
    Vp = st.number_input("Pore Volume Vp (res m³)", value=100000.0)
    Soi = st.number_input("Initial Oil Saturation Soi", value=0.70)
    Sor = st.number_input("Residual Oil Saturation Sor", value=0.25)
    Bo = st.number_input("Oil FVF Bo (res m³/ST m³)", value=1.20)
    mu_w = 1.0
    krw_end, kro_end = 0.30, 0.80
    krw_star, kro_star = 0.10, 0.30
    dp_ref, mu_ref, k_ref, q_ref = 0.50, 1.0, 100.0, 100.0
    dp_max = 4.0

# --- التحقق من صحة المدخلات (Input Validation Checks) ---
errors = []
if mu_o <= 0 or k <= 0 or q <= 0 or f_sigma <= 0 or mu_selected <= 0:
    errors.append("❌ Viscosities (μo, μinj), permeability (k), rate (q), and IFT multiplier (fσ) must be strictly positive (> 0).")
if not (0 <= Ev <= 1):
    errors.append("❌ Contacted fraction (Ev) must be between 0 and 1.")
if not (0 <= Sor <= Soi <= 1) or Soi <= 0:
    errors.append("❌ Saturations must satisfy 0 ≤ Sor ≤ Soi ≤ 1 and Soi > 0.")

if errors:
    for err in errors:
        st.error(err)
    st.stop()

# --- الخريطة التفاعلية والروابط العلمية ---
st.markdown("---")
st.subheader("🗺️ Interactive Concept Map & Scientific Connections")

col_map1, col_map2, col_map3 = st.columns(3)
with col_map1:
    st.success("🔗 **Link 1 (Inventory ↔ Mobility):** Improving mobility ratio ($M \\le 1$) stabilizes the displacement front, reducing viscous fingering and helping contact bypassed oil ($1 - E_v$).")
with col_map2:
    st.warning("🔗 **Link 2 (Mobility ↔ Pressure):** Increasing $\\mu_{inj}$ lowers endpoint $M$ (favorable), but linearly increases segment pressure drop $\\Delta p$ at fixed $q$ (Darcy's law).")
with col_map3:
    st.info("🔗 **Link 3 (Capillary ↔ Inventory):** Lowering IFT ($f_\\sigma < 1$) reduces capillary trapping forces, which in field practice targets contacted residual oil ($S_{or}$), unlike viscosity control.")

# التنقل بين الوحدات الأربع
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "1️⃣ Oil Inventory & Recovery",
    "2️⃣ Mobility & Fractional Flow",
    "3️⃣ Pressure & Feasible Window",
    "4️⃣ Capillary Trapping",
    "📊 Compare & Engineering Decision"
])

# --- الوحدة 1: مخزون النفط ---
with tab1:
    st.header("Module 1: Oil Inventory & Recovery")
    st.latex(r"V_{oi} = V_p S_{oi}, \quad V_{o,prod} = V_p E_v (S_{oi} - S_{or}), \quad E_D = \frac{S_{oi}-S_{or}}{S_{oi}}, \quad E = E_v E_D")
    
    V_oi = Vp * Soi
    V_prod = Vp * Ev * (Soi - Sor)
    V_contact_rem = Vp * Ev * Sor
    V_uncontact_rem = Vp * (1 - Ev) * Soi
    closure = V_prod + V_contact_rem + V_uncontact_rem
    Np_st = V_prod / Bo
    ED = (Soi - Sor) / Soi
    E_overall = Ev * ED

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Initial Oil (Voi)", f"{V_oi:,.1f} res m³")
    c2.metric("Produced Oil (Res)", f"{V_prod:,.1f} res m³")
    c3.metric("Produced Oil (Surface)", f"{Np_st:,.1f} ST m³")
    c4.metric("Overall Recovery (E)", f"{E_overall*100:.2f} %")

    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Remaining in Contact", f"{V_contact_rem:,.1f} res m³")
    c6.metric("Remaining Uncontacted", f"{V_uncontact_rem:,.1f} res m³")
    c7.metric("Displacement Eff. (ED)", f"{ED*100:.2f} %")
    c8.metric("Material Balance Check", f"{closure:,.1f} res m³ ✅")

    st.caption("📝 **Manual Calculation Reference:** See Handwritten Calculations PDF, Page 1 (Section 1).")

# --- الحسابات المشتركة للوحدتين 2 و 3 ---
trial_visc = [1.0, 2.0, 4.0, 6.0, 8.0, 10.0]
M_trials = [(krw_end / mu) / (kro_end / mu_o) for mu in trial_visc]
dp_trials = [dp_ref * (mu / mu_ref) * (k_ref / k) * (q / q_ref) for mu in trial_visc]

mu_min = (krw_end / kro_end) * mu_o
mu_max = dp_max / (dp_ref * (1.0 / mu_ref) * (k_ref / k) * (q / q_ref))

M_sel = (krw_end / mu_selected) / (kro_end / mu_o)
dp_sel = dp_ref * (mu_selected / mu_ref) * (k_ref / k) * (q / q_ref)
margin_sel = dp_max - dp_sel

fw_water = 1.0 / (1.0 + (kro_star / mu_o) / (krw_star / mu_w))
fw_sel = 1.0 / (1.0 + (kro_star / mu_o) / (krw_star / mu_selected))

# --- الوحدة 2: الحركية والتدفق الكسري ---
with tab2:
    st.header("Module 2: Endpoint Mobility Ratio & Local Fractional Flow")
    st.latex(r"M = \frac{k_{rw,end}/\mu_{inj}}{k_{ro,end}/\mu_o}, \qquad f_w(S_w^*=0.50) = \frac{1}{1 + \frac{k_{ro}^*/\mu_o}{k_{rw}^*/\mu_{inj}}}")
    
    col_m1, col_m2, col_m3 = st.columns(3)
    col_m1.metric("Min Continuous μinj (M ≤ 1)", f"{mu_min:.4f} cP")
    col_m2.metric("Local fw (Water, 1 cP)", f"{fw_water:.4f}")
    col_m3.metric(f"Local fw (Selected, {mu_selected} cP)", f"{fw_sel:.4f}")

    df_m = pd.DataFrame({
        "Injectant Viscosity μinj (cP)": trial_visc,
        "Endpoint Mobility Ratio M (-)": [round(m, 4) for m in M_trials],
        "Meets M ≤ 1?": ["✅ Yes" if m <= 1.0 else "❌ No" for m in M_trials]
    })
    st.dataframe(df_m, use_container_width=True)
    st.info("💡 **Why two states?** Endpoint $M$ compares fluids at their extreme ends (behind vs. ahead of front) to assess front stability, whereas local $f_w$ evaluates co-flowing phases at an intermediate saturation ($S_w^* = 0.50$).")

# --- الوحدة 3: الضغط واللزوجة المجدية ---
with tab3:
    st.header("Module 3: Segment Pressure Drop & Feasible Viscosity Screening")
    st.latex(r"\Delta p = \Delta p_{ref} \times \frac{\mu_{inj}}{\mu_{ref}} \times \frac{k_{ref}}{k} \times \frac{q}{q_{ref}} \le 4.0\text{ MPa}")

    col_p1, col_p2, col_p3, col_p4 = st.columns(4)
    col_p1.metric("Max Continuous μinj", f"{mu_max:.4f} cP")
    col_p2.metric("Selected M", f"{M_sel:.4f}", delta="Feasible" if M_sel <= 1 else "M > 1", delta_color="normal" if M_sel <= 1 else "inverse")
    col_p3.metric("Selected Δp", f"{dp_sel:.4f} MPa", delta="Feasible" if dp_sel <= dp_max else "Exceeds 4 MPa", delta_color="normal" if dp_sel <= dp_max else "inverse")
    col_p4.metric("Pressure Margin", f"{margin_sel:.4f} MPa")

    if mu_min <= mu_max:
        feasible_trials = [mu for mu in trial_visc if mu_min <= mu <= mu_max]
        if feasible_trials:
            st.success(f"✅ **Feasible Continuous Interval:** [{mu_min:.4f}, {mu_max:.4f}] cP | **Lowest Feasible Trial Viscosity:** {min(feasible_trials)} cP")
        else:
            suggested = round((mu_min + mu_max) / 2, 2)
            st.warning(f"⚠️ **Feasible Continuous Interval:** [{mu_min:.4f}, {mu_max:.4f}] cP is nonempty, but NO grid value fits! Suggested intermediate viscosity: **{suggested} cP**.")
    else:
        q_max_limit = q_ref * (dp_max / dp_ref) * (mu_ref / mu_min) * (k / k_ref)
        st.error(f"❌ **Infeasible at current rate!** Lower bound ({mu_min:.4f} cP) > Upper bound ({mu_max:.4f} cP). Maximum rate allowing M ≤ 1 & Δp ≤ 4.0 MPa is **q_max = {q_max_limit:.2f} res m³/day** (at μinj = {mu_min:.4f} cP, zero pressure margin).")

    df_p = pd.DataFrame({
        "Injectant Viscosity (cP)": trial_visc,
        "M (-)": [round(m, 4) for m in M_trials],
        "Δp (MPa)": [round(p, 4) for p in dp_trials],
        "Overall Feasibility": ["✅ FEASIBLE" if (m <= 1.0 and p <= dp_max) else "❌ Infeasible" for m, p in zip(M_trials, dp_trials)]
    })
    st.dataframe(df_p, use_container_width=True)

    # الرسوم البيانية المطلوبة
    mu_range = np.linspace(0.5, 11.0, 200)
    M_curve = (krw_end / mu_range) / (kro_end / mu_o)
    dp_curve = dp_ref * (mu_range / mu_ref) * (k_ref / k) * (q / q_ref)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))
    
    # Plot 1: Viscosity vs M
    ax1.plot(mu_range, M_curve, 'b-', linewidth=2, label='Endpoint M')
    ax1.axhline(1.0, color='r', linestyle='--', label='Limit M = 1.0')
    ax1.scatter([mu_selected], [M_sel], color='green', s=100, zorder=5, label=f'Selected ({mu_selected} cP, M={M_sel:.2f})')
    ax1.set_xlabel("Injectant Viscosity μinj (cP)")
    ax1.set_ylabel("Endpoint Mobility Ratio M (-)")
    ax1.set_title("Injectant Viscosity vs. Mobility Ratio")
    ax1.grid(True, alpha=0.3)
    ax1.legend()

    # Plot 2: Viscosity vs Pressure Drop
    ax2.plot(mu_range, dp_curve, 'darkorange', linewidth=2, label='Segment Δp')
    ax2.axhline(dp_max, color='r', linestyle='--', label='Limit Δp = 4.0 MPa')
    ax2.scatter([mu_selected], [dp_sel], color='green', s=100, zorder=5, label=f'Selected ({mu_selected} cP, Δp={dp_sel:.2f} MPa)')
    ax2.set_xlabel("Injectant Viscosity μinj (cP)")
    ax2.set_ylabel("Segment Pressure Drop Δp (MPa)")
    ax2.set_title("Injectant Viscosity vs. Pressure Drop")
    ax2.grid(True, alpha=0.3)
    ax2.legend()

    plt.tight_layout()
    st.pyplot(fig)

# --- الوحدة 4: الاحتباس الشعري ---
with tab4:
    st.header("Module 4: Capillary Trapping Scale")
    st.latex(r"P_c = \frac{2 \sigma \cos\theta}{r} \implies \frac{P_{c,new}}{P_{c,initial}} = f_\sigma")
    st.metric("Capillary Pressure Ratio (Pc,new / Pc,initial)", f"{f_sigma:.3f}")
    st.warning("⚠️ **Model Scope Note:** Changing $f_\\sigma$ scales the capillary entry pressure proportionally, which indicates potential to mobilize trapped oil if capillary number increases sufficiently. However, this module **does not** predict a new $S_{or}$, $E_v$, or incremental oil recovery without experimental Capillary Desaturation Curves (CDC).")

# --- الملخص والمقارنة ---
with tab5:
    st.header("Engineering Decision & Case B Summary")
    st.markdown(f"""
    * **Target Remaining Oil:** In Case B ($E_v = {Ev}$), **{V_uncontact_rem:,.0f} res m³** remains uncontacted ($67\\%$ of remaining oil), while **{V_contact_rem:,.0f} res m³** is trapped as residual oil in swept pores. Viscosity control ($M \\le 1$) primarily targets improving sweep to contact bypassed oil.
    * **Selected Viscosity:** **{mu_selected} cP** yields $M = {M_sel:.3f} \\le 1$ and $\\Delta p = {dp_sel:.3f}\\text{{ MPa}} \\le 4.0\\text{{ MPa}}$ (Pressure margin = **{margin_sel:.3f} MPa**).
    """)