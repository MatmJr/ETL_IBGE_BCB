from etl.UpdateDB import *
from etl.bcb import *

update = UpdateDB()

periodo = "201401-201701"
periodo_trimestre = "-2"

bcb_tri = "20161"

update.UpdatePmc(periodo)
update.UpdatePmcAtividades(periodo)
update.UpdatePmsAtividades(periodo)
update.UpdatePmsAtividadesLocalidades(periodo)
update.UpdatePnadcTaxaOcupacao(periodo_trimestre)
update.UpdateIpcaVariacaoMensal(periodo)

update.UpdateBancoCentral(bcb_tri)
