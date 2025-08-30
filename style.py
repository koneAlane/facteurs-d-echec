from streamlit import markdown
def styleText():
   return  markdown("""
    <style>
            .romantic{
                display:block}
            .romantic .bleu{
                color:white;background-color:blue;font-size:18px;padding:3%;border-radius:12px;margin-bottom:5%}
            .romantic .rouge{
                color:white;background-color:tomato;font-size:18px;padding:3%;border-radius:12px;margin-bottom:5%;}
            .age{
                border-radius:10px;
                border: 1px groove cyan;
                background-color:blue;
                display:flex;
                text-align:center;
                padding-left:20%;
                padding-top:1%;
                padding-bottom:1%;
                }
                .age div{
                color:white;
                font-size:18px;
                margin-left:8%
                }
                .genre{
                text-align:center;
                background-color:gray;
                color:white;
                padding:1%;
                font-size:16px;
                border-radius:12px;
                }
                .img1{margin-left:20%;width:800px;height:400px}
                </style>
                """, unsafe_allow_html=True)