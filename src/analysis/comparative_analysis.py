"""Statistical comparative analysis between AI and Manual claims"""
import pandas as pd
import numpy as np
from typing import Dict, Tuple
from scipy import stats
from scipy.stats import mannwhitneyu, ttest_ind, chi2_contingency
import warnings
warnings.filterwarnings('ignore')


class ComparativeAnalyzer:
    """Perform statistical comparative analysis"""
    
    def __init__(self, config: dict = None):
        """
        Initialize comparative analyzer
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.alpha = 0.05  # Significance level
    
    def compare_continuous_variable(self, df: pd.DataFrame,
                                   variable: str,
                                   group_column: str = 'claim_type',
                                   parametric: bool = False) -> Dict:
        """
        Compare continuous variable between groups
        
        Args:
            df: Input DataFrame
            variable: Variable to compare
            group_column: Column defining groups
            parametric: If True, use t-test; otherwise Mann-Whitney U
            
        Returns:
            Dictionary with test results
        """
        groups = df[group_column].unique()
        
        if len(groups) != 2:
            print(f"Warning: Expected 2 groups, found {len(groups)}")
            return {}
        
        group1_name, group2_name = groups[0], groups[1]
        group1_data = df[df[group_column] == group1_name][variable].dropna()
        group2_data = df[df[group_column] == group2_name][variable].dropna()
        
        # Descriptive statistics
        results = {
            'variable': variable,
            'group1': group1_name,
            'group2': group2_name,
            'group1_n': len(group1_data),
            'group2_n': len(group2_data),
            'group1_mean': group1_data.mean(),
            'group2_mean': group2_data.mean(),
            'group1_std': group1_data.std(),
            'group2_std': group2_data.std(),
            'group1_median': group1_data.median(),
            'group2_median': group2_data.median()
        }
        
        # Statistical test
        if parametric:
            statistic, p_value = ttest_ind(group1_data, group2_data)
            test_name = 't-test'
        else:
            statistic, p_value = mannwhitneyu(group1_data, group2_data, alternative='two-sided')
            test_name = 'Mann-Whitney U'
        
        results.update({
            'test': test_name,
            'statistic': statistic,
            'p_value': p_value,
            'significant': p_value < self.alpha
        })
        
        # Effect size (Cohen's d)
        pooled_std = np.sqrt((group1_data.std()**2 + group2_data.std()**2) / 2)
        if pooled_std > 0:
            cohens_d = (group1_data.mean() - group2_data.mean()) / pooled_std
            results['cohens_d'] = cohens_d
            results['effect_size'] = self._interpret_cohens_d(cohens_d)
        
        return results
    
    def _interpret_cohens_d(self, d: float) -> str:
        """Interpret Cohen's d effect size"""
        abs_d = abs(d)
        if abs_d < 0.2:
            return 'negligible'
        elif abs_d < 0.5:
            return 'small'
        elif abs_d < 0.8:
            return 'medium'
        else:
            return 'large'
    
    def compare_categorical_variable(self, df: pd.DataFrame,
                                    variable: str,
                                    group_column: str = 'claim_type') -> Dict:
        """
        Compare categorical variable between groups using Chi-square test
        
        Args:
            df: Input DataFrame
            variable: Categorical variable to compare
            group_column: Column defining groups
            
        Returns:
            Dictionary with test results
        """
        # Create contingency table
        contingency_table = pd.crosstab(df[group_column], df[variable])
        
        # Chi-square test
        chi2, p_value, dof, expected = chi2_contingency(contingency_table)
        
        results = {
            'variable': variable,
            'test': 'Chi-square',
            'chi2': chi2,
            'p_value': p_value,
            'degrees_of_freedom': dof,
            'significant': p_value < self.alpha,
            'contingency_table': contingency_table
        }
        
        # Cramér's V for effect size
        n = contingency_table.sum().sum()
        min_dim = min(contingency_table.shape) - 1
        cramers_v = np.sqrt(chi2 / (n * min_dim))
        results['cramers_v'] = cramers_v
        
        return results
    
    def comprehensive_comparison(self, df: pd.DataFrame,
                                group_column: str = 'claim_type') -> Dict:
        """
        Perform comprehensive comparison on all relevant variables
        
        Args:
            df: Input DataFrame
            group_column: Column defining groups
            
        Returns:
            Dictionary with all comparison results
        """
        print(f"\n{'='*60}")
        print("COMPREHENSIVE COMPARATIVE ANALYSIS")
        print(f"{'='*60}\n")
        
        results = {}
        
        # Continuous variables to compare
        continuous_vars = [
            'rating',
            'sentiment_compound',
            'risk_perception_index',
            'speed_net_score',
            'transparency_score',
            'satisfaction_score',
            'trust_score'
        ]
        
        print("Continuous Variables:")
        print("-" * 60)
        
        for var in continuous_vars:
            if var in df.columns:
                result = self.compare_continuous_variable(df, var, group_column)
                results[var] = result
                self._print_comparison_result(result)
        
        # Categorical variables
        categorical_vars = ['sentiment_label']
        
        if any(var in df.columns for var in categorical_vars):
            print("\nCategorical Variables:")
            print("-" * 60)
        
        for var in categorical_vars:
            if var in df.columns:
                result = self.compare_categorical_variable(df, var, group_column)
                results[var] = result
                self._print_categorical_result(result)
        
        # Summary
        print(f"\n{'='*60}")
        print("SUMMARY")
        print(f"{'='*60}")
        
        significant_vars = [var for var, res in results.items() 
                          if res.get('significant', False)]
        
        print(f"\nSignificant differences found in {len(significant_vars)} variables:")
        for var in significant_vars:
            effect = results[var].get('effect_size') or results[var].get('cramers_v')
            print(f"  - {var} (effect: {effect})")
        
        return results
    
    def _print_comparison_result(self, result: Dict):
        """Print comparison result in readable format"""
        var = result['variable']
        print(f"\n{var}:")
        print(f"  {result['group1']}: mean={result['group1_mean']:.3f}, "
              f"median={result['group1_median']:.3f}, n={result['group1_n']}")
        print(f"  {result['group2']}: mean={result['group2_mean']:.3f}, "
              f"median={result['group2_median']:.3f}, n={result['group2_n']}")
        print(f"  {result['test']}: statistic={result['statistic']:.3f}, "
              f"p={result['p_value']:.4f} {'***' if result['p_value'] < 0.001 else '**' if result['p_value'] < 0.01 else '*' if result['p_value'] < 0.05 else 'ns'}")
        
        if 'cohens_d' in result:
            print(f"  Effect size (Cohen's d): {result['cohens_d']:.3f} ({result['effect_size']})")
    
    def _print_categorical_result(self, result: Dict):
        """Print categorical comparison result"""
        var = result['variable']
        print(f"\n{var}:")
        print(result['contingency_table'])
        print(f"  Chi-square: {result['chi2']:.3f}, p={result['p_value']:.4f} "
              f"{'***' if result['p_value'] < 0.001 else '**' if result['p_value'] < 0.01 else '*' if result['p_value'] < 0.05 else 'ns'}")
        print(f"  Cramér's V: {result['cramers_v']:.3f}")
    
    def correlation_analysis(self, df: pd.DataFrame,
                           variables: list = None) -> pd.DataFrame:
        """
        Perform correlation analysis
        
        Args:
            df: Input DataFrame
            variables: List of variables to correlate
            
        Returns:
            Correlation matrix
        """
        if variables is None:
            variables = [
                'rating', 'sentiment_compound', 'risk_perception_index',
                'speed_net_score', 'transparency_score', 
                'satisfaction_score', 'trust_score'
            ]
        
        # Filter to existing columns
        variables = [v for v in variables if v in df.columns]
        
        if not variables:
            print("No valid variables found for correlation analysis")
            return pd.DataFrame()
        
        # Calculate correlations
        corr_matrix = df[variables].corr()
        
        print("\nCorrelation Matrix:")
        print(corr_matrix.round(3))
        
        return corr_matrix
    
    def regression_analysis(self, df: pd.DataFrame,
                          target: str = 'rating',
                          predictors: list = None) -> Dict:
        """
        Perform regression analysis
        
        Args:
            df: Input DataFrame
            target: Target variable
            predictors: List of predictor variables
            
        Returns:
            Dictionary with regression results
        """
        from sklearn.linear_model import LinearRegression
        from sklearn.metrics import r2_score, mean_squared_error
        
        if predictors is None:
            predictors = [
                'sentiment_compound', 'risk_perception_index',
                'speed_net_score', 'transparency_score'
            ]
        
        # Filter to existing columns
        predictors = [p for p in predictors if p in df.columns]
        
        if not predictors or target not in df.columns:
            print("Invalid variables for regression")
            return {}
        
        # Prepare data
        X = df[predictors].dropna()
        y = df.loc[X.index, target]
        
        # Fit model
        model = LinearRegression()
        model.fit(X, y)
        
        # Predictions
        y_pred = model.predict(X)
        
        # Results
        results = {
            'target': target,
            'predictors': predictors,
            'coefficients': dict(zip(predictors, model.coef_)),
            'intercept': model.intercept_,
            'r_squared': r2_score(y, y_pred),
            'rmse': np.sqrt(mean_squared_error(y, y_pred)),
            'n_samples': len(X)
        }
        
        print(f"\nRegression Analysis: Predicting {target}")
        print("-" * 60)
        print(f"R-squared: {results['r_squared']:.3f}")
        print(f"RMSE: {results['rmse']:.3f}")
        print("\nCoefficients:")
        for pred, coef in results['coefficients'].items():
            print(f"  {pred}: {coef:.3f}")
        print(f"  Intercept: {results['intercept']:.3f}")
        
        return results


if __name__ == "__main__":
    # Test comparative analyzer
    np.random.seed(42)
    
    sample_data = {
        'claim_type': ['ai'] * 50 + ['manual'] * 50,
        'rating': np.concatenate([
            np.random.normal(4.2, 0.8, 50),
            np.random.normal(3.5, 1.0, 50)
        ]),
        'sentiment_compound': np.concatenate([
            np.random.normal(0.5, 0.3, 50),
            np.random.normal(0.1, 0.4, 50)
        ]),
        'risk_perception_index': np.concatenate([
            np.random.normal(0.3, 0.15, 50),
            np.random.normal(0.6, 0.2, 50)
        ]),
        'speed_net_score': np.concatenate([
            np.random.normal(3, 1, 50),
            np.random.normal(-2, 1, 50)
        ]),
        'transparency_score': np.concatenate([
            np.random.normal(2, 0.8, 50),
            np.random.normal(0, 1, 50)
        ])
    }
    
    df = pd.DataFrame(sample_data)
    
    analyzer = ComparativeAnalyzer()
    
    # Comprehensive comparison
    results = analyzer.comprehensive_comparison(df)
    
    # Correlation analysis
    corr = analyzer.correlation_analysis(df)
    
    # Regression analysis
    reg_results = analyzer.regression_analysis(df)

