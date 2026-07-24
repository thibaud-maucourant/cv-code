"""
Routes pour la gestion des domaines (matières et métiers)
"""
from fastapi import APIRouter, HTTPException
from ..models.domain import DomainModel, Domain
from typing import List

router = APIRouter(prefix="/api/domains", tags=["domains"])


@router.get("/", response_model=List[DomainModel])
async def get_all_domains():
    """
    Récupère tous les domaines disponibles (matières scolaires et métiers).
    """
    return DomainModel.get_all()


@router.get("/school", response_model=List[DomainModel])
async def get_school_subjects():
    """
    Récupère uniquement les matières scolaires.
    """
    all_domains = DomainModel.get_all()
    school_domains = [d for d in all_domains if d["category"] == "scolaire"]
    return school_domains


@router.get("/trades", response_model=List[DomainModel])
async def get_trade_domains():
    """
    Récupère uniquement les domaines métiers.
    """
    all_domains = DomainModel.get_all()
    trade_domains = [d for d in all_domains if d["category"] == "metier"]
    return trade_domains


@router.get("/{domain_name}", response_model=DomainModel)
async def get_domain(domain_name: str):
    """
    Récupère les informations d'un domaine spécifique.
    """
    all_domains = DomainModel.get_all()
    for domain in all_domains:
        if domain["name"].value == domain_name:
            return domain
    
    raise HTTPException(status_code=404, detail="Domaine non trouvé")
