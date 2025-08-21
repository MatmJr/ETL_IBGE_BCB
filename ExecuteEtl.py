from etl.UpdateDB import *
from etl.bcb import *

update = UpdateDB()

# periodo = "202001-202508"
# periodo_trimestre = "-25"
periodo = "197912-202507" #numero indice

bcb_tri = "20252"

# update.UpdatePmc(periodo)
# update.UpdatePmcAtividades(periodo)
# update.UpdatePmsAtividades(periodo)
# update.UpdatePmsAtividadesLocalidades(periodo)
# update.UpdatePnadcTaxaOcupacao(periodo_trimestre)
# update.UpdateIpcaVariacaoMensal(periodo)
update.UpdateIpcaNumeroIndice(periodo)

# update.UpdateBancoCentral(bcb_tri)
