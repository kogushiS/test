import streamlit as st
import time as time
import altair as alt
import datetime as datetime
from streamlit_option_menu import option_menu
from filtro import Filtros
from conexao import Conexao
from noticias import Noticia
from exportacao import Exportacao
import pandas as pd
import calendar


consulta = Conexao.conecta_bd()
df_compras = consulta[1]
fornecedor = consulta[2]
grupo_produto = consulta[3]
classificacao = consulta[4]
numero_boleto = consulta[5]
produto = consulta[6]
df_cadastro_funcionarios = consulta[8]
nome_funcionario = consulta[9]

class TelaPrincipal:
    def __init__(self):
        self.filtro = Filtros()

    # FILTROS DATA
    def varDataInicial(self):
        # datas que inicia o sistema
        tempo = time.time()
        tempo_local = time.localtime(tempo)
        with st.sidebar:
            self.filtro.data_inicial = st.date_input(
                'Data inicial', 
                datetime.date(tempo_local[0], tempo_local[1], 1), format='DD/MM/YYYY') 
            
    def varDataFinal(self):
        with st.sidebar:
            self.filtro.data_final = st.date_input(
                'Data final', 
                datetime.date.today(), format='DD/MM/YYYY')
            
    # FILTROS VENDAS
    def varPeriodo(self):
        self.filtro.varPeriodo = st.multiselect(
                'Selecione o Período',
                ('Almoço', 'Jantar'),
                placeholder='Escolha o período')

    # FILTROS COMPRAS
    def varFornecedor(self):
        self.filtro.varFornecedor = st.multiselect(           
            'Selecione o Fornecedor', 
            fornecedor,
            placeholder='Escolha fornecedor')
        
    def varClassificacao(self):
        self.filtro.varClassificacao = st.multiselect(
            'Selecione a Classificação:',
            classificacao,
            placeholder='Escolha uma opção')

    def varGrupoProduto(self):
        self.filtro.varGrupoProduto = st.multiselect(
            'Selecione o Grupo:',
            grupo_produto,
            placeholder='Escolha um grupo')
        
    def varProduto(self):
        self.filtro.varProduto = st.multiselect(
            'Selecione o Produto:',
            produto,
            placeholder='Escolha o produto')
        
    def varNumeroBoleto(self):
        self.filtro.varNumeroBoleto = st.multiselect(
            'Seleciona número do boleto',
            numero_boleto,
            placeholder='Digite número boleto')

    def varFormaPagamento(self):
        # Exclua os valores em branco da coluna 'forma_pagamento'
        forma_pagamento = df_compras.dropna(subset=['forma_pagamento'])
                
        self.filtro.varFormaPagamento = st.multiselect(
            'Selecione forma de pagamento',
            forma_pagamento['forma_pagamento'].unique(),
            placeholder='Forma de pagamento'
        )

    def varIDCompra(self):
        self.filtro.varIDCompra = st.multiselect(
            'Selecione ID',
            df_compras['ID'],
            placeholder='Digite número ID')
    
    # FILTROS PESSOAS
    def varNomeFunc(self):
        self.filtro.varNomeFunc = st.multiselect(
            'Nome Funcionário',
            df_cadastro_funcionarios['nome'].unique(),
            placeholder='Selecione Funcionários'
        )
    
    def varCargo(self):
        self.filtro.varCargo = st.multiselect(
            'Cargo',
            df_cadastro_funcionarios['cargo'].unique(),
            default=[]
,            placeholder='Selecione cargo'
        )

    def varSetor(self):
        self.filtro.varSetor = st.multiselect(
            'Setor', 
            df_cadastro_funcionarios['setor'].unique(),
            default=[],
            placeholder='Selecione setor'
        )

    def varDataContratacao(self):
        data = df_cadastro_funcionarios['data_contratacao'] = pd.to_datetime(df_cadastro_funcionarios['data_contratacao'], errors='coerce')
        
        # dropna() eu dropei as linhas nulas    
        data = data.dropna().dt.strftime('%d/%m/%Y').unique()
        self.filtro.varDataContratacao = st.multiselect(
            'Data de Contratação',
            data,
            placeholder='Selecione data contratação'
        )

    # SIDERBAR
    def sidebar_vendas(self):
        with st.sidebar:
            self.varDataInicial()
            self.varDataFinal()
            self.varPeriodo()

            Exportacao.download_vendas(self)
            # Chama o método estático para obter as notícias
            articles = Noticia.get_noticias()
            if articles:
                # Exibe as notícias chamando o método estático para mostrar as notícias
                Noticia.show_news(articles)
            else:
                st.write("Não foi possível carregar as notícias. Tente novamente mais tarde.")

    def sidebar_compras(self):
        with st.sidebar:
            self.varDataInicial()
            self.varDataFinal()
            self.varIDCompra()
            self.varFornecedor()
            self.varClassificacao()
            self.varGrupoProduto()
            self.varProduto()
            self.varNumeroBoleto()
            self.varFormaPagamento()
            Exportacao.download_compras(self)
    
    def sidebar_pessoas(self):
        with st.sidebar:
            self.varDataInicial()
            self.varDataFinal()
            self.varNomeFunc()
            self.varCargo()
            self.varSetor()
            self.varDataContratacao()
            st.write('---')
            with st.expander(label='Exportar Tabelas', expanded=False):
                Exportacao.download_cadastro(self)
                Exportacao.download_admissao(self)
                Exportacao.download_pg_func(self)

    def sidebar_fechamento(self):
        with st.sidebar:
            self.varDataInicial()
            self.varDataFinal()

    def sidebar_vallet(self):
        with st.sidebar:
            self.varDataInicial()
            self.varDataFinal()
            self.varPeriodo()
            Exportacao.download_vallet(self)

    def home(self):
        # Use st.markdown() para adicionar um cabeçalho personalizado com HTML e CSS
        st.markdown(
            f'<h2 style="color:Red;">Koguchi Sushi Restaurante</h2>',
            unsafe_allow_html=True)
        
        # menu de navegação - é possivel colocar dentro do sideBar
        self.selected = option_menu(
        menu_title = 'Painel de Navegação',
        menu_icon = 'cast', # icone do titulo
        options = ['Vendas', 'Compras', 'Pessoas', 'Vallet', 'Fechamento'],
        # link para consultar os nomes dos icones https://icons.getbootstrap.com/
        icons = ['receipt', 'wallet2', 'people-fill', 'car-front-fill', 'bar-chart'],    # bell, grid
        default_index = 0,
        orientation='horizontal')
        
        if self.selected == 'Vendas':
            self.sidebar_vendas()
            self.navegacao_vendas()
        elif self.selected == 'Compras':
            self.sidebar_compras()
            self.navegacao_compras()
        elif self.selected == 'Pessoas':
            self.sidebar_pessoas()
            self.navegacao_funcionarios()
        elif self.selected == 'Vallet':
            self.sidebar_vallet()
            self.navegacao_vallet()
        else:
            self.sidebar_fechamento()
            tab1, tab2, tab3, tab4 = st.tabs(['Resumo', 'Análise Vendas', 'Análise Compras', 'Análise Funcionários'])
            with tab1:
                st.markdown('Resumo das Vendas')
                self.cards_resumo_vendas()
                st.write('---')
                st.markdown('Resumo do Vallet')
                self.cards_resumo_vallet()
                st.write('---')
                st.markdown('Resumo das Compras')
                self.cards_resumo_compras()
                st.write('---')
                st.markdown('Resumo da Mão de Obra')
                self.card_resumo_Fuc()
                st.write('---')

                def graf_receita_despesa():
                    df_pg_fuc = self.valores_pg_func
                    # Gráfico Receita, Despesa e Diferença
                    receita = self.valores_vendas.groupby(['data_venda'])['total'].sum().reset_index()
                    vallet = self.valores_vallet.groupby(['data_vallet'])['total'].sum().reset_index()
                    despesa_compras = self.valores_compras.groupby(['data_compra'])['valor_compra'].sum().reset_index()
                    despesas_func = df_pg_fuc.groupby(['data_pagamento'])['valor_pago'].sum().reset_index()

                    # Renomear as colunas de data para que fiquem consistentes entre os DataFrames
                    vallet.rename(columns={'data_vallet': 'data'}, inplace=True)
                    despesa_compras.rename(columns={'data_compra': 'data'}, inplace=True)
                    despesas_func.rename(columns={'data_pagamento': 'data'}, inplace=True)
                    receita.rename(columns={'data_venda': 'data'}, inplace=True)

                    # Converter todas as colunas de data para o tipo datetime
                    receita['data'] = pd.to_datetime(receita['data'])
                    vallet['data'] = pd.to_datetime(vallet['data'])
                    despesa_compras['data'] = pd.to_datetime(despesa_compras['data'])
                    despesas_func['data'] = pd.to_datetime(despesas_func['data'])

                    # Mesclar as tabelas com base na coluna 'data'
                    df_merged = pd.merge(receita, vallet, on='data', how='outer')
                    df_merged = pd.merge(df_merged, despesa_compras, on='data', how='outer')
                    df_merged = pd.merge(df_merged, despesas_func, on='data', how='outer')

                    # Preencher valores NaN resultantes das junções com 0 (opcional)
                    df_merged.fillna(0, inplace=True)
                    df_merged['Receita'] = df_merged['total_x'] + df_merged['total_y']
                    df_merged['Despesa'] = df_merged['valor_compra'] + df_merged['valor_pago']
                    df = df_merged.drop(['total_x', 'total_y', 'valor_compra', 'valor_pago'], axis=1)
                    df['Diferença'] = df['Receita'] - df['Despesa']

                    # df['Mês'] = df['data'].dt.month.apply(lambda x: calendar.month_abbr[x])
                    df['Mês'] = df['data'].dt.month.apply(lambda x: calendar.month_abbr[x])

                    # Adicionar a coluna do número do mês e nome do mês para posteriormente ordenar
                    df['Num_Mês'] = df['data'].dt.month
                    
                    df = df.groupby(['Mês', 'Num_Mês'])[['Receita', 'Despesa', 'Diferença']].sum().reset_index()

                    df = df.sort_values(by='Num_Mês').drop(['Num_Mês'], axis=1)

                    df['Acumulado'] = df['Diferença'].cumsum()

                    # Derretendo o DataFrame para um formato longo adequado para Altair
                    df_melted = df.melt(id_vars=['Mês'], value_vars=['Receita', 'Despesa', 'Diferença', 'Acumulado'], 
                                        var_name='Tipo', value_name='Valor')
                    
                    ordem_meses = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
                    ordem_tipo = ['Receita', 'Despesa', 'Diferença', 'Acumulado']

                    chart = alt.Chart(df_melted).mark_bar().encode(
                                                                    x=alt.X('Mês:N', sort=ordem_meses, axis=alt.Axis(title='Meses')),
                                                                    y='Valor:Q',
                                                                    xOffset=alt.X('Tipo:N', sort=ordem_tipo),
                                                                    color=alt.Color('Tipo:N', scale=alt.Scale(scheme='tableau10'))
                                                                    )
                    # Calculate the mean of Valor for each Mês
                    mean_valor = df_melted.groupby('Mês')['Valor'].mean().reset_index()
                    
                    # Create a line chart for the mean of Valor
                    line_chart = alt.Chart(mean_valor).mark_line(color='lightblue', interpolate='basis').encode(
                                                                    x=alt.X('Mês:N', sort=ordem_meses),
                                                                    y='Valor:Q'
                                                                     ).properties(title='Vendas VS Despesas')
                    final_chart = alt.layer(chart, line_chart)
                    return final_chart

                def graf_rodizio():
                    df_vendas = self.valores_vendas.loc[:, ['data_venda', 'periodo', 'qtd_rodizio']]
                    df_vendas['Mês'] = df_vendas['data_venda'].dt.month.apply(lambda x: calendar.month_abbr[x])
                    df_vendas = df_vendas.groupby(['Mês', 'periodo'])['qtd_rodizio'].sum().reset_index()
                    ordem_meses = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
                    chart = alt.Chart(df_vendas).mark_bar().encode(
                                                                    x=alt.X('Mês:N', sort=ordem_meses, axis=alt.Axis(title='Meses')),
                                                                    y=alt.Y('qtd_rodizio:Q', axis=alt.Axis(title='Período')),
                                                                    color=alt.Color('periodo:N', scale=alt.Scale(scheme='tableau10'))
                                                                    ).properties(title='Rodízio')
                    # Calculate the mean of Valor for each Mês
                    mean_valor = df_vendas.groupby('Mês')['qtd_rodizio'].mean().reset_index()
                    
                    # Create a line chart for the mean of Valor
                    line_chart = alt.Chart(mean_valor).mark_line(color='lightblue', interpolate='monotone').encode(
                                                                    x=alt.X('Mês:N', sort=ordem_meses),
                                                                    y='qtd_rodizio:Q'
                                                                     )
                    chart = alt.layer(chart, line_chart)                    
                    return chart
                
                st.altair_chart(graf_receita_despesa(), use_container_width=True)
                st.altair_chart(graf_rodizio(), use_container_width=True)

            with tab2:
                self.tableau_vendas()
            with tab3:
                self.tableau_compras()
            with tab4:
                self.tableau_pg_funcionario() #Func_Pagamento