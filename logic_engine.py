class KnowledgeBase:
    def __init__(self):
        # Attributes
        self.facts = set()      # To store unique string fact
        self.rules = []         # To store rules as Tuples: (premise_list, conclusion_string)

    def tell_fact(self, fact: str):
        """ADD fact_string TO facts"""
        self.facts.add(fact)

    def tell_rule(self, premise_list: list, conclusion: str):
        """APPEND Tuple(premise_list, conclusion_string) TO rules"""
        self.rules.append((premise_list, conclusion))

    def clear_facts(self):
        """EMPTY the facts Set"""
        self.facts.clear()

    def forward_chain(self):
        """Data-Driven Forward Chaining algorithm"""
        new_facts_added = True

        while new_facts_added == True:
            new_facts_added = False

            for premises, conclusion in self.rules:
                if conclusion not in self.facts:
                    # Modus Ponens Check
                    # IF ALL premises ARE IN facts:
                    if all(premise in self.facts for premise in premises):
                        # ADD conclusion TO facts
                        self.tell_fact(conclusion)
                        new_facts_added = True
