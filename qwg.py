<<<<<<< HEAD
import streamlit as st
import pandas as pd
from datetime import datetime
import io
from streamlit.components.v1 import html as st_html

# ========== 工具函数 ==========
def fmt_price(v):
    try:
        v = float(v)
    except Exception:
        return str(v)
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return s if s != "" else "0"

def render_ticket_inline(order_df, total, title="🍢 野串主攻队"):
    """在页面内渲染 58mm 热敏小票，并提供打印按钮"""
    # 组装表格行
    rows_html = ""
    for _, r in order_df.iterrows():
        name = r["品名"]
        qty = int(r["数量"])
        price = fmt_price(r["价格"])
        sub = fmt_price(r["小计"])
        rows_html += f"<tr><td>{name}</td><td>{qty}</td><td>¥{price}</td><td>¥{sub}</td></tr>"

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    html_doc = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8" />
<style>
  /* 打印时只显示小票 */
  @media print {{
    body * {{ visibility: hidden; }}
    #ticket, #ticket * {{ visibility: visible; }}
    #ticket {{ position: fixed; left: 0; top: 0; }}
  }}
  /* 58mm 热敏宽度与样式 */
  #ticket {{
    width: 58mm;
    font: 13px/1.4 Consolas, Menlo, monospace;
    color: #000;
    background: #fff;
    padding: 8px 8px 16px;
    border: 1px dashed #ddd;
    border-radius: 6px;
  }}
  #ticket h2 {{ margin: 0 0 6px; text-align: center; }}
  #ticket .ts {{ text-align: center; margin-bottom: 6px; }}
  #ticket table {{ width: 100%; border-collapse: collapse; }}
  #ticket th, #ticket td {{
    padding: 4px 0;
    border-bottom: 1px dashed #000;
    text-align: left;
    word-break: break-all;
  }}
  #ticket th:nth-child(2), #ticket td:nth-child(2) {{ width: 18%; text-align: right; }}
  #ticket th:nth-child(3), #ticket td:nth-child(3) {{ width: 22%; text-align: right; }}
  #ticket th:nth-child(4), #ticket td:nth-child(4) {{ width: 22%; text-align: right; }}
  #ticket tfoot td {{ font-weight: 700; }}
  #ticket .thanks {{ text-align: center; margin-top: 8px; }}
  .print-bar {{ margin: 8px 0 16px; }}
</style>
</head>
<body>
  <div class="print-bar">
    <button onclick="window.print()">🖨️ 打印小票</button>
  </div>
  <div id="ticket" aria-label="receipt">
    <h2>{title}</h2>
    <div class="ts">{now_str}</div>
    <table>
      <thead><tr><th>品名</th><th>数量</th><th>单价</th><th>小计</th></tr></thead>
      <tbody>{rows_html}</tbody>
      <tfoot><tr><td colspan="3">总计</td><td>¥{fmt_price(total)}</td></tr></tfoot>
    </table>
    <div class="thanks">谢谢光临！</div>
  </div>
</body>
</html>"""
    # 直接内联渲染（不弹新窗口）
    st_html(html_doc, height=380, scrolling=True)

# ========== 回调函数 ==========
def update_order(category, item_name, price):
    key = f"{category}_{item_name}_qty"
    qty = int(st.session_state.get(key, 0))
    try:
        price = float(price)
    except Exception:
        price = 0.0

    if qty > 0:
        st.session_state.order[f"{category}_{item_name}"] = {
            "品名": item_name,
            "价格": price,
            "数量": qty,
            "小计": price * qty
        }
    elif f"{category}_{item_name}" in st.session_state.order:
        del st.session_state.order[f"{category}_{item_name}"]

# ========== 页面设置 ==========
st.set_page_config(page_title="🍢 烧烤点单系统 (增强版)", page_icon="🍢", layout="wide")
st.title("🍢 野串主攻队 · 增强版点单系统")

# ========== 读取菜单数据 ==========
@st.cache_data
def load_menu():
    df = pd.read_csv(r"d:\001code\112shaokao\menu.csv", encoding="utf-8-sig")
    if "价格" in df.columns:
        df["价格"] = pd.to_numeric(df["价格"], errors="coerce").fillna(0.0)
    return df

menu_df = load_menu()

# ========== 搜索 ==========
search = st.text_input("🔍 搜索菜品（输入关键字）").strip()
if search:
    menu_df = menu_df[menu_df["品名"].fillna("").str.contains(search, case=False)]
if menu_df.empty:
    st.info("没有找到匹配的菜品，请更换关键字。")

# 分类
categories = list(menu_df["分类"].dropna().unique())

# 会话状态初始化
if "order" not in st.session_state:
    st.session_state.order = {}
if "confirm_checkout" not in st.session_state:
    st.session_state.confirm_checkout = False
# 用于渲染上一次小票
if "last_order_df" not in st.session_state:
    st.session_state.last_order_df = None
if "last_total" not in st.session_state:
    st.session_state.last_total = 0.0
if "show_ticket" not in st.session_state:
    st.session_state.show_ticket = False

# 分类颜色
category_colors = {
    "肉类": "#FF9800",
    "蔬菜": "#4CAF50",
    "海鲜": "#FFC107",
    "主食": "#9C27B0",
    "饮品": "#00BCD4",
    "小吃": "#FFC107"
}

# ========== 显示菜单 ==========
st.subheader("📋 菜单")
for category in categories:
    cat_df = menu_df[menu_df["分类"] == category]
    if cat_df.empty:
        continue

    bg_color = category_colors.get(category, "#E0E0E0")
    text_color = "#000000" if bg_color != "#9C27B0" else "#FFFFFF"

    st.markdown(f"""
    <div style="background-color:{bg_color};color:{text_color};padding:10px;border-radius:5px;margin-bottom:15px;">
        <h3 style="margin:0;">{category}</h3>
    </div>
    """, unsafe_allow_html=True)

    cols = st.columns(min(len(cat_df), 3))
    for idx, row in cat_df.reset_index(drop=True).iterrows():
        col = cols[idx % 3]
        with col:
            name = str(row.get("品名", ""))
            price = row.get("价格", 0.0)
            icon = "" if pd.isna(row.get("图标")) else str(row.get("图标"))
            st.markdown(f"**{icon} {name}**")
            st.markdown(f"价格: ¥{fmt_price(price)}/串")
            img = row.get("图片")
            if pd.notna(img):
                st.image(img, width=120)

            current_qty = int(st.session_state.order.get(f"{category}_{name}", {}).get("数量", 0))
            st.number_input(
                "数量",
                min_value=0,
                max_value=100,
                step=1,
                value=current_qty,
                key=f"{category}_{name}_qty",
                on_change=update_order,
                args=(category, name, price)
            )

    st.markdown("<hr style='margin:20px 0;'>", unsafe_allow_html=True)

# ========== 订单摘要 ==========
st.subheader("🛒 订单摘要")
if st.session_state.order:
    order_df = pd.DataFrame(st.session_state.order).T[["品名", "价格", "数量", "小计"]]
    order_df.index = range(1, len(order_df) + 1)

    st.dataframe(order_df, use_container_width=True)

    total = float(order_df["小计"].sum())
    st.metric(label="总计", value=f"¥{fmt_price(total)}")

    # 导出按钮（Excel 优先，失败则降级 CSV）
    buf = io.BytesIO()
    dl_mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    dl_name = f"订单_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    try:
        order_df.to_excel(buf, index=False)  # 不强制 engine
        buf.seek(0)
        data_bytes = buf.getvalue()
    except Exception:
        dl_mime = "text/csv"
        dl_name = f"订单_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        data_bytes = order_df.to_csv(index=False).encode("utf-8-sig")
    st.download_button("📥 导出订单", data=data_bytes, file_name=dl_name, mime=dl_mime)

    # 结算
    if not st.session_state.confirm_checkout and st.button("✅ 结算"):
        st.session_state.confirm_checkout = True

    if st.session_state.confirm_checkout:
        st.warning("确定要结算吗？此操作会清空当前购物车！")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔹 确定", use_container_width=True):
                # 写入历史
                out_df = order_df.copy()
                out_df["时间"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                with open("history_orders.csv", "a", encoding="utf-8-sig") as f:
                    out_df.to_csv(f, header=f.tell() == 0, index=False)

                # 保存小票快照（用于清空后仍能展示/打印）
                st.session_state.last_order_df = order_df.copy()
                st.session_state.last_total = total
                st.session_state.show_ticket = True

                # 清空购物车、关闭确认
                st.session_state.order.clear()
                st.session_state.confirm_checkout = False
                st.success("✅ 订单已提交！小票已生成，见下方。")
        with col2:
            if st.button("❌ 取消", use_container_width=True):
                st.session_state.confirm_checkout = False
else:
    st.info("您的购物车是空的，请选择菜品。")

# ========== 小票区域（内联渲染，不弹窗） ==========
if st.session_state.show_ticket and st.session_state.last_order_df is not None:
    st.subheader("🧾 小票")
    render_ticket_inline(st.session_state.last_order_df, st.session_state.last_total)

# ========== 页脚 ==========
st.markdown("---")
st.markdown(f"© {datetime.now().year} 野串主攻队 · 烧烤点单系统")
=======
import streamlit as st
import pandas as pd
from datetime import datetime
import io
from streamlit.components.v1 import html as st_html

# ========== 工具函数 ==========
def fmt_price(v):
    try:
        v = float(v)
    except Exception:
        return str(v)
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return s if s != "" else "0"

def render_ticket_inline(order_df, total, title="🍢 野串主攻队"):
    """在页面内渲染 58mm 热敏小票，并提供打印按钮"""
    # 组装表格行
    rows_html = ""
    for _, r in order_df.iterrows():
        name = r["品名"]
        qty = int(r["数量"])
        price = fmt_price(r["价格"])
        sub = fmt_price(r["小计"])
        rows_html += f"<tr><td>{name}</td><td>{qty}</td><td>¥{price}</td><td>¥{sub}</td></tr>"

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    html_doc = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8" />
<style>
  /* 打印时只显示小票 */
  @media print {{
    body * {{ visibility: hidden; }}
    #ticket, #ticket * {{ visibility: visible; }}
    #ticket {{ position: fixed; left: 0; top: 0; }}
  }}
  /* 58mm 热敏宽度与样式 */
  #ticket {{
    width: 58mm;
    font: 13px/1.4 Consolas, Menlo, monospace;
    color: #000;
    background: #fff;
    padding: 8px 8px 16px;
    border: 1px dashed #ddd;
    border-radius: 6px;
  }}
  #ticket h2 {{ margin: 0 0 6px; text-align: center; }}
  #ticket .ts {{ text-align: center; margin-bottom: 6px; }}
  #ticket table {{ width: 100%; border-collapse: collapse; }}
  #ticket th, #ticket td {{
    padding: 4px 0;
    border-bottom: 1px dashed #000;
    text-align: left;
    word-break: break-all;
  }}
  #ticket th:nth-child(2), #ticket td:nth-child(2) {{ width: 18%; text-align: right; }}
  #ticket th:nth-child(3), #ticket td:nth-child(3) {{ width: 22%; text-align: right; }}
  #ticket th:nth-child(4), #ticket td:nth-child(4) {{ width: 22%; text-align: right; }}
  #ticket tfoot td {{ font-weight: 700; }}
  #ticket .thanks {{ text-align: center; margin-top: 8px; }}
  .print-bar {{ margin: 8px 0 16px; }}
</style>
</head>
<body>
  <div class="print-bar">
    <button onclick="window.print()">🖨️ 打印小票</button>
  </div>
  <div id="ticket" aria-label="receipt">
    <h2>{title}</h2>
    <div class="ts">{now_str}</div>
    <table>
      <thead><tr><th>品名</th><th>数量</th><th>单价</th><th>小计</th></tr></thead>
      <tbody>{rows_html}</tbody>
      <tfoot><tr><td colspan="3">总计</td><td>¥{fmt_price(total)}</td></tr></tfoot>
    </table>
    <div class="thanks">谢谢光临！</div>
  </div>
</body>
</html>"""
    # 直接内联渲染（不弹新窗口）
    st_html(html_doc, height=380, scrolling=True)

# ========== 回调函数 ==========
def update_order(category, item_name, price):
    key = f"{category}_{item_name}_qty"
    qty = int(st.session_state.get(key, 0))
    try:
        price = float(price)
    except Exception:
        price = 0.0

    if qty > 0:
        st.session_state.order[f"{category}_{item_name}"] = {
            "品名": item_name,
            "价格": price,
            "数量": qty,
            "小计": price * qty
        }
    elif f"{category}_{item_name}" in st.session_state.order:
        del st.session_state.order[f"{category}_{item_name}"]

# ========== 页面设置 ==========
st.set_page_config(page_title="🍢 烧烤点单系统 (增强版)", page_icon="🍢", layout="wide")
st.title("🍢 野串主攻队 · 增强版点单系统")

# ========== 读取菜单数据 ==========
@st.cache_data
def load_menu():
    df = pd.read_csv(r"menu.csv", encoding="utf-8-sig")
    if "价格" in df.columns:
        df["价格"] = pd.to_numeric(df["价格"], errors="coerce").fillna(0.0)
    return df

menu_df = load_menu()

# ========== 搜索 ==========
search = st.text_input("🔍 搜索菜品（输入关键字）").strip()
if search:
    menu_df = menu_df[menu_df["品名"].fillna("").str.contains(search, case=False)]
if menu_df.empty:
    st.info("没有找到匹配的菜品，请更换关键字。")

# 分类
categories = list(menu_df["分类"].dropna().unique())

# 会话状态初始化
if "order" not in st.session_state:
    st.session_state.order = {}
if "confirm_checkout" not in st.session_state:
    st.session_state.confirm_checkout = False
# 用于渲染上一次小票
if "last_order_df" not in st.session_state:
    st.session_state.last_order_df = None
if "last_total" not in st.session_state:
    st.session_state.last_total = 0.0
if "show_ticket" not in st.session_state:
    st.session_state.show_ticket = False

# 分类颜色
category_colors = {
    "肉类": "#FF9800",
    "蔬菜": "#4CAF50",
    "海鲜": "#FFC107",
    "主食": "#9C27B0",
    "饮品": "#00BCD4",
    "小吃": "#FFC107"
}

# ========== 显示菜单 ==========
st.subheader("📋 菜单")
for category in categories:
    cat_df = menu_df[menu_df["分类"] == category]
    if cat_df.empty:
        continue

    bg_color = category_colors.get(category, "#E0E0E0")
    text_color = "#000000" if bg_color != "#9C27B0" else "#FFFFFF"

    st.markdown(f"""
    <div style="background-color:{bg_color};color:{text_color};padding:10px;border-radius:5px;margin-bottom:15px;">
        <h3 style="margin:0;">{category}</h3>
    </div>
    """, unsafe_allow_html=True)

    cols = st.columns(min(len(cat_df), 3))
    for idx, row in cat_df.reset_index(drop=True).iterrows():
        col = cols[idx % 3]
        with col:
            name = str(row.get("品名", ""))
            price = row.get("价格", 0.0)
            icon = "" if pd.isna(row.get("图标")) else str(row.get("图标"))
            st.markdown(f"**{icon} {name}**")
            st.markdown(f"价格: ¥{fmt_price(price)}/串")
            img = row.get("图片")
            if pd.notna(img):
                st.image(img, width=120)

            current_qty = int(st.session_state.order.get(f"{category}_{name}", {}).get("数量", 0))
            st.number_input(
                "数量",
                min_value=0,
                max_value=100,
                step=1,
                value=current_qty,
                key=f"{category}_{name}_qty",
                on_change=update_order,
                args=(category, name, price)
            )

    st.markdown("<hr style='margin:20px 0;'>", unsafe_allow_html=True)

# ========== 订单摘要 ==========
st.subheader("🛒 订单摘要")
if st.session_state.order:
    order_df = pd.DataFrame(st.session_state.order).T[["品名", "价格", "数量", "小计"]]
    order_df.index = range(1, len(order_df) + 1)

    st.dataframe(order_df, use_container_width=True)

    total = float(order_df["小计"].sum())
    st.metric(label="总计", value=f"¥{fmt_price(total)}")

    # 导出按钮（Excel 优先，失败则降级 CSV）
    buf = io.BytesIO()
    dl_mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    dl_name = f"订单_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    try:
        order_df.to_excel(buf, index=False)  # 不强制 engine
        buf.seek(0)
        data_bytes = buf.getvalue()
    except Exception:
        dl_mime = "text/csv"
        dl_name = f"订单_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        data_bytes = order_df.to_csv(index=False).encode("utf-8-sig")
    st.download_button("📥 导出订单", data=data_bytes, file_name=dl_name, mime=dl_mime)

    # 结算
    if not st.session_state.confirm_checkout and st.button("✅ 结算"):
        st.session_state.confirm_checkout = True

    if st.session_state.confirm_checkout:
        st.warning("确定要结算吗？此操作会清空当前购物车！")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔹 确定", use_container_width=True):
                # 写入历史
                out_df = order_df.copy()
                out_df["时间"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                with open("history_orders.csv", "a", encoding="utf-8-sig") as f:
                    out_df.to_csv(f, header=f.tell() == 0, index=False)

                # 保存小票快照（用于清空后仍能展示/打印）
                st.session_state.last_order_df = order_df.copy()
                st.session_state.last_total = total
                st.session_state.show_ticket = True

                # 清空购物车、关闭确认
                st.session_state.order.clear()
                st.session_state.confirm_checkout = False
                st.success("✅ 订单已提交！小票已生成，见下方。")
        with col2:
            if st.button("❌ 取消", use_container_width=True):
                st.session_state.confirm_checkout = False
else:
    st.info("您的购物车是空的，请选择菜品。")

# ========== 小票区域（内联渲染，不弹窗） ==========
if st.session_state.show_ticket and st.session_state.last_order_df is not None:
    st.subheader("🧾 小票")
    render_ticket_inline(st.session_state.last_order_df, st.session_state.last_total)

# ========== 页脚 ==========
st.markdown("---")
st.markdown(f"© {datetime.now().year} 野串主攻队 · 烧烤点单系统")

>>>>>>> 893d8319334d1139fa01c09f209e6d92f30993b5
